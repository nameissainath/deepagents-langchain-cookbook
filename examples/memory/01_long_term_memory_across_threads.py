"""
Memory 01 — Long-term memory across threads
===========================================

DeepAgents treats memory as FILES. The agent reads from / writes to a
file like /memories/preferences.md, and a BACKEND decides where the file
actually lives.

To make memory survive between conversations (= "threads"), we route
the /memories/ path to a `StoreBackend` backed by a `LangGraph store`.

This script shows the canonical learn-then-recall flow:

    Thread A
        user: "I prefer concise bullet points and Python examples."
        agent: writes that into /memories/preferences.md

    Thread B (new thread, same store)
        user: "How should I learn pandas?"
        agent: first reads /memories/preferences.md,
               then answers in concise bullets with Python examples.

Doc: https://docs.langchain.com/oss/python/deepagents/memory

Run:
    uv run python examples/memory/01_long_term_memory_across_threads.py
"""

from dotenv import load_dotenv
from langchain_core.utils.uuid import uuid7
from langgraph.store.memory import InMemoryStore

from deepagents import create_deep_agent
from deepagents.backends import CompositeBackend, StateBackend, StoreBackend
from deepagents.backends.utils import create_file_data

load_dotenv()


NAMESPACE = ("user-alice",)
MEMORY_PATH = "/memories/preferences.md"

# IMPORTANT: StoreBackend STRIPS its route prefix ("/memories/") when it
# stores a file. So the actual key inside the store namespace is
# everything AFTER the prefix.
STORE_KEY = "/preferences.md"


store = InMemoryStore()

store.put(
    NAMESPACE,
    STORE_KEY,
    create_file_data("## Preferences\n- (none yet)\n"),
)


SYSTEM_PROMPT = f"""You are a coding tutor with a LONG-TERM MEMORY FILE at {MEMORY_PATH}.

Strict rules — follow them every turn, no exceptions:

1. FIRST, call read_file("{MEMORY_PATH}") to load the user's known preferences.

2. If the user states a NEW preference (e.g. "I prefer X"):
   - Use edit_file("{MEMORY_PATH}", old_string=..., new_string=...) to update
     the file. (write_file is blocked for files that already exist.)
   - Do NOT just say "saved" — you MUST actually call edit_file.
   - Then briefly confirm what you stored.

3. If the user asks a CONTENT question, answer in the format the memory file
   says they prefer.

Keep all replies under 120 words.
"""


def build_agent():
    return create_deep_agent(
        model="openai:gpt-4o-mini",
        memory=[MEMORY_PATH],
        system_prompt=SYSTEM_PROMPT,
        backend=CompositeBackend(
            default=StateBackend(),
            routes={
                "/memories/": StoreBackend(namespace=lambda rt: NAMESPACE),
            },
        ),
        store=store,
    )


print("=" * 60)
print("THREAD A — teach the agent a preference")
print("=" * 60)
agent_a = build_agent()
result_a = agent_a.invoke(
    {"messages": [{"role": "user", "content": (
        "Remember this for future chats: I prefer CONCISE bullet points "
        "and Python examples (not TypeScript)."
    )}]},
    config={"configurable": {"thread_id": str(uuid7())}},
)
msg = result_a["messages"][-1].content
print(msg[0]["text"] if isinstance(msg, list) else msg)


print("\n" + "=" * 60)
print("STORED FILE on disk-equivalent (cross-thread):")
print("=" * 60)
item = store.get(NAMESPACE, STORE_KEY)
print(item.value["content"] if item else "(not found)")


print("\n" + "=" * 60)
print("THREAD B — new thread, same store. Agent should recall.")
print("=" * 60)
agent_b = build_agent()
result_b = agent_b.invoke(
    {"messages": [{"role": "user", "content": "How should I start learning pandas?"}]},
    config={"configurable": {"thread_id": str(uuid7())}},
)
msg = result_b["messages"][-1].content
print(msg[0]["text"] if isinstance(msg, list) else msg)
