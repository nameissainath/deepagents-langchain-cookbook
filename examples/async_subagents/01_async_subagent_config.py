"""
Async Subagents 01 — Configuration + tool inspection
====================================================

REGULAR (sync) subagents BLOCK the supervisor — the supervisor waits
for the subagent to finish before it can talk to the user again.

ASYNC subagents return a TASK ID immediately, run in the background,
and the supervisor stays free to keep chatting. The supervisor can:

    start_async_task   - launch a new background task
    check_async_task   - read its current status / result
    update_async_task  - send fresh instructions mid-flight
    cancel_async_task  - stop it
    list_async_tasks   - list everything tracked

These 5 tools are added automatically by `AsyncSubAgentMiddleware`
when you pass any `AsyncSubAgent` into `create_deep_agent(subagents=...)`.

WHY THIS DEMO IS CONFIG-ONLY:
Async subagents talk to an Agent Protocol server (e.g. `langgraph dev`
or LangSmith Deployments). To actually RUN the background tasks, the
supervisor must be served from a deployment that registers the subagent
graphs in `langgraph.json`. Inside a plain `python script.py`, no
server exists — calling start_async_task would fail at runtime.

So this script does two things you CAN run locally:

  1. Build the supervisor with two AsyncSubAgent specs.
  2. Print out the supervisor's tool list to PROVE the 5 async
     orchestration tools were attached.

Doc: https://docs.langchain.com/oss/python/deepagents/async-subagents

Run:
    uv run python examples/async_subagents/01_async_subagent_config.py
"""

from dotenv import load_dotenv
from deepagents import AsyncSubAgent, create_deep_agent

load_dotenv()


async_subagents = [
    AsyncSubAgent(
        name="researcher",
        description=(
            "Long-running web research agent. Use it for questions that need "
            "many searches and synthesis. Launch it in the background and let "
            "the user keep chatting."
        ),
        graph_id="researcher",
    ),
    AsyncSubAgent(
        name="coder",
        description=(
            "Code-writing agent. Use for non-trivial coding tasks the user "
            "is happy to leave running while they continue the conversation."
        ),
        graph_id="coder",
    ),
]


agent = create_deep_agent(
    model="openai:gpt-4o-mini",
    subagents=async_subagents,
    system_prompt=(
        "You orchestrate two background agents: 'researcher' and 'coder'. "
        "When the user asks for something long-running, START the matching "
        "async task and IMMEDIATELY return control to the user with the "
        "task_id. NEVER call check_async_task right after starting one — "
        "wait for the user to ask for an update."
    ),
)


print("=" * 60)
print("Supervisor tool list (proves async middleware mounted)")
print("=" * 60)

tool_names = sorted(t.name for t in agent.nodes["tools"].bound.tools_by_name.values())
async_tools = [n for n in tool_names if "async_task" in n]
other_tools = [n for n in tool_names if "async_task" not in n]

print("\nAsync orchestration tools (added by AsyncSubAgentMiddleware):")
for n in async_tools:
    print(f"  - {n}")

print("\nOther built-in tools on the supervisor:")
for n in other_tools:
    print(f"  - {n}")


print("\n" + "=" * 60)
print("To actually RUN background tasks, deploy with `langgraph dev`")
print("and register all three graphs in langgraph.json:")
print("=" * 60)
print(r"""
{
  "graphs": {
    "supervisor": "./examples/async_subagents/01_async_subagent_config.py:agent",
    "researcher": "./your_researcher_graph.py:graph",
    "coder":      "./your_coder_graph.py:graph"
  }
}

Then:    langgraph dev --n-jobs-per-worker 10
""")
