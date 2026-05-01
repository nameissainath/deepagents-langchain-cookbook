"""
Subagents 03 — Context in Subagents
===================================

When you call the supervisor with a `context=...` object, that SAME context
flows automatically to:
    - all subagents
    - all tools (via `runtime.context`)

This is the production pattern for passing user IDs, session info, or
per-subagent settings without using globals.

This file shows TWO patterns side by side:

    A) Shared parent context
       Tools in BOTH the supervisor and subagent read the same fields
       (e.g. `user_id`, `session_id`).

    B) Per-subagent settings (namespaced fields)
       The Context dataclass also carries fields like `researcher_max_depth`
       that only the researcher's tool reads. Other tools simply ignore them.

Doc: https://docs.langchain.com/oss/python/deepagents/subagents#context-management

Run:
    uv run python examples/subagents/03_context_in_subagents.py
"""

from dataclasses import dataclass

from dotenv import load_dotenv
from deepagents import create_deep_agent
from langchain.tools import tool, ToolRuntime

load_dotenv()


@dataclass
class AppContext:
    """App-wide context that flows from the supervisor down to every subagent."""

    user_id: str
    session_id: str
    researcher_max_depth: int | None = None


@tool
def whoami(runtime: ToolRuntime[AppContext]) -> str:
    """Return the current user / session ids from runtime context."""
    ctx = runtime.context
    return f"user={ctx.user_id} session={ctx.session_id}"


@tool
def deep_search(query: str, runtime: ToolRuntime[AppContext]) -> str:
    """Mock search that respects researcher-specific depth from context."""
    depth = runtime.context.researcher_max_depth or 1
    print(
        f"[subagent.deep_search] called with query={query!r} | "
        f"received depth={depth} from runtime.context  "
        f"(user_id={runtime.context.user_id})"
    )
    fake_hits = [f"hit-{i+1} for {query!r}" for i in range(depth)]
    return f"(depth={depth}) " + " | ".join(fake_hits)


researcher = {
    "name": "researcher",
    "description": (
        "Use this agent to research a topic. Always call deep_search ONCE."
    ),
    "system_prompt": (
        "You are a researcher.\n"
        "1. Call deep_search ONCE with the user's topic.\n"
        "2. Reply with ONLY the literal tool output, prefixed by 'RESULT: '. "
        "Do NOT rewrite, summarize, or expand it."
    ),
    "tools": [deep_search],
}


agent = create_deep_agent(
    model="openai:gpt-4o-mini",
    tools=[whoami],
    system_prompt=(
        "You are a supervisor.\n"
        "1. Call `whoami` to identify the session.\n"
        "2. Delegate research to the `researcher` subagent via the `task` tool.\n"
        "3. In your final reply, quote the whoami output AND the subagent's "
        "RESULT line verbatim — do not rewrite them."
    ),
    subagents=[researcher],
    context_schema=AppContext,
)


result = agent.invoke(
    {"messages": [{"role": "user", "content": "Research 'agentic AI'."}]},
    context=AppContext(
        user_id="alice-42",
        session_id="sess-777",
        researcher_max_depth=3,
    ),
)

msg = result["messages"][-1].content
print("=" * 60)
print("FINAL SUPERVISOR REPLY")
print("=" * 60)
print(msg[0]["text"] if isinstance(msg, list) else msg)


print("\n" + "=" * 60)
print("RAW TOOL OUTPUTS  (proves context propagation)")
print("=" * 60)
from langchain_core.messages import ToolMessage
for m in result["messages"]:
    if isinstance(m, ToolMessage):
        name = getattr(m, "name", "?")
        content = m.content if isinstance(m.content, str) else str(m.content)
        print(f"[{name}] {content[:200]}")

print(
    "\nIf you see `(depth=3)` in any tool output above, the subagent's "
    "tool successfully read `researcher_max_depth=3` from the SAME "
    "AppContext you passed to the supervisor."
)
