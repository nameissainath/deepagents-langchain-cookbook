"""
Memory 02 — Memory on REAL disk
================================

In example 01 we used a `StoreBackend(InMemoryStore())` — memory lived
in RAM and vanished when the script ended. Here we swap it for
`FilesystemBackend(root_dir=...)`. Now `/memories/preferences.md`
becomes an ACTUAL FILE you can open with Notepad / VS Code.

After this script runs, look at:

    examples/memory/_data/memories/preferences.md

You'll find the file the agent wrote, persisted between runs.

NOTE: This example DELIBERATELY does NOT clear the data folder on each
run, so you can:
  - Run it once  → file appears, agent stores a preference.
  - Run it again → agent reads what it wrote LAST time, no seeding needed.

Doc: https://docs.langchain.com/oss/python/deepagents/memory

Run:
    uv run python examples/memory/02_memory_on_real_disk.py
"""

from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, ToolMessage

from deepagents import create_deep_agent
from deepagents.backends.filesystem import FilesystemBackend

load_dotenv()


ROOT = Path(__file__).parent / "_data"
ROOT.mkdir(parents=True, exist_ok=True)
(ROOT / "memories").mkdir(parents=True, exist_ok=True)

MEMORY_FILE_ON_DISK = ROOT / "memories" / "preferences.md"
if not MEMORY_FILE_ON_DISK.exists():
    MEMORY_FILE_ON_DISK.write_text("## Preferences\n- (none yet)\n", encoding="utf-8")


SYSTEM_PROMPT = """You are a coding tutor with a long-term MEMORY FILE at
/memories/preferences.md.

Strict rules — follow exactly:
1. FIRST call read_file("/memories/preferences.md").
2. If the user states a NEW preference, you MUST call edit_file with:
     file_path="/memories/preferences.md",
     old_string=<an exact line currently in the file>,
     new_string=<the replacement>
   Do NOT just say "saved" — you have to actually call edit_file.
3. Then briefly tell the user what you remembered.

Keep replies under 80 words.
"""


agent = create_deep_agent(
    model="openai:gpt-4o-mini",
    memory=["/memories/preferences.md"],
    system_prompt=SYSTEM_PROMPT,
    backend=FilesystemBackend(root_dir=str(ROOT), virtual_mode=True),
)


print(f"Memory file lives on disk at:\n  {MEMORY_FILE_ON_DISK}")
print(f"Current contents BEFORE this run:\n---")
print(MEMORY_FILE_ON_DISK.read_text(encoding="utf-8"))
print("---\n")


result = agent.invoke({"messages": [{"role": "user", "content": (
    "Remember this for next time: I prefer code in Python with type hints, "
    "and I like answers in numbered steps."
)}]})


print("Tool calls the agent actually made:")
for m in result["messages"]:
    if isinstance(m, AIMessage) and m.tool_calls:
        for tc in m.tool_calls:
            print(f"  -> {tc['name']}({tc['args']})")
    if isinstance(m, ToolMessage):
        text = m.content if isinstance(m.content, str) else str(m.content)
        print(f"  <- {m.name}: {text[:120]}")


msg = result["messages"][-1].content
print("\nAGENT REPLY:")
print(msg[0]["text"] if isinstance(msg, list) else msg)


print("\nContents AFTER this run:\n---")
print(MEMORY_FILE_ON_DISK.read_text(encoding="utf-8"))
print("---")
print("\nRe-run this script to see the agent READ what it wrote.")
