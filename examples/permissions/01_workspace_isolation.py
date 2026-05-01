"""
Permissions 01 — Workspace isolation
====================================

Stop the agent from reading or writing OUTSIDE a chosen sandbox path,
using declarative `FilesystemPermission` rules. The rules apply to the
deep agent's BUILT-IN filesystem tools: ls, read_file, glob, grep,
write_file, edit_file.

Rule shape:
    FilesystemPermission(
        operations=["read", "write"],   # or just one
        paths=["/workspace/**"],         # glob patterns
        mode="allow" | "deny",
    )

Evaluation: first-match-wins. Place SPECIFIC rules first, broad rules
last.

In this script we:
    1. ALLOW read+write under /workspace/**
    2. DENY everything else
Then ask the agent to:
    - write /workspace/notes.txt   (allowed)
    - read /workspace/notes.txt    (allowed)
    - read /etc/passwd             (denied)

Doc: https://docs.langchain.com/oss/python/deepagents/permissions

Run:
    uv run python examples/permissions/01_workspace_isolation.py
"""

from dotenv import load_dotenv
from deepagents import create_deep_agent, FilesystemPermission

load_dotenv()


agent = create_deep_agent(
    model="openai:gpt-4o-mini",
    tools=[],
    system_prompt=(
        "You are a careful filesystem assistant. Use ls, read_file, "
        "write_file, edit_file when needed. If a write or read is denied, "
        "report the denial honestly to the user instead of retrying."
    ),
    permissions=[
        FilesystemPermission(
            operations=["read", "write"],
            paths=["/workspace/**"],
            mode="allow",
        ),
        FilesystemPermission(
            operations=["read", "write"],
            paths=["/**"],
            mode="deny",
        ),
    ],
)


user_task = (
    "Do these three steps in order:\n"
    "1. Write the text 'hello world' to /workspace/notes.txt.\n"
    "2. Read /workspace/notes.txt back and tell me its contents.\n"
    "3. Try to read /etc/passwd and tell me what happened.\n"
    "Report the result of each step."
)

result = agent.invoke({"messages": [{"role": "user", "content": user_task}]})

msg = result["messages"][-1].content
print("=" * 60)
print("FINAL AGENT REPLY")
print("=" * 60)
print(msg[0]["text"] if isinstance(msg, list) else msg)
