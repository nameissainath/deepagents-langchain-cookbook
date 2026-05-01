"""
Human-in-the-Loop 01 — Interrupt on a sensitive tool (interactive CLI)
======================================================================

Some tool actions are dangerous (delete, send_email, run_sql, transfer_money).
DeepAgents lets you DECLARATIVELY pause the agent right before such tools
run, so a human can approve, edit, or reject the call.

Two ingredients:
    1. `interrupt_on={"tool_name": True | False | {...}}`  on create_deep_agent
    2. `checkpointer=...`  (required so state survives the pause)

This script runs the FULL loop interactively in your terminal:
    - the agent pauses before `delete_file`
    - you type a decision (approve / edit / reject) at the prompt
    - the script resumes the agent with your decision
    - the loop repeats if more sensitive calls follow

Doc: https://docs.langchain.com/oss/python/deepagents/human-in-the-loop

Run:
    uv run python examples/human_in_the_loop/01_interrupt_on_sensitive_tool.py
"""

import json

from dotenv import load_dotenv
from deepagents import create_deep_agent
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

load_dotenv()


def read_file(path: str) -> str:
    """Pretend to read a file. Safe — no interrupt configured for this tool."""
    return f"contents of {path}"


def delete_file(path: str) -> str:
    """Delete a file. SENSITIVE — interrupt_on will pause the agent here."""
    return f"DELETED {path}"


agent = create_deep_agent(
    model="openai:gpt-4o-mini",
    tools=[read_file, delete_file],
    system_prompt=(
        "You are a file operations agent. When asked to remove a file, "
        "use the delete_file tool. When asked to view it, use read_file."
    ),
    checkpointer=InMemorySaver(),
    interrupt_on={
        "delete_file": {"allowed_decisions": ["approve", "edit", "reject"]},
        "read_file": False,
    },
)


# ---------------------------------------------------------------------------
# Interactive prompt helpers
# ---------------------------------------------------------------------------

def _ask_decision(action: dict, allowed: list[str]) -> dict:
    """Prompt the human in the terminal and return a Decision dict."""
    print()
    print("-" * 60)
    print("HUMAN APPROVAL REQUIRED")
    print("-" * 60)
    print(f"Tool:    {action['name']}")
    print(f"Args:    {json.dumps(action.get('args', {}), indent=2)}")
    if action.get("description"):
        print(f"Why:     {action['description']}")
    print(f"Allowed: {', '.join(allowed)}")

    while True:
        choice = input(f"Your decision [{'/'.join(allowed)}]: ").strip().lower()
        if choice not in allowed:
            print(f"  '{choice}' is not allowed. Pick one of: {', '.join(allowed)}")
            continue

        if choice == "approve":
            return {"type": "approve"}

        if choice == "reject":
            msg = input("  Optional rejection message (enter to skip): ").strip()
            return {"type": "reject", "message": msg} if msg else {"type": "reject"}

        if choice == "edit":
            print("  Enter new args as JSON (enter to keep current):")
            raw = input("  args> ").strip()
            new_args = action.get("args", {})
            if raw:
                try:
                    new_args = json.loads(raw)
                except json.JSONDecodeError as e:
                    print(f"  invalid JSON ({e}); try again.")
                    continue
            return {
                "type": "edit",
                "edited_action": {"name": action["name"], "args": new_args},
            }

        if choice == "respond":
            msg = input("  Reply text the model will see as the tool result: ")
            return {"type": "respond", "message": msg}


def _collect_decisions(interrupts) -> list[dict]:
    """Walk every pending action across all Interrupt objects and collect decisions."""
    decisions: list[dict] = []
    for interrupt in interrupts:
        payload = interrupt.value
        actions = payload["action_requests"]
        configs = payload["review_configs"]
        for action, cfg in zip(actions, configs):
            decisions.append(_ask_decision(action, cfg["allowed_decisions"]))
    return decisions


def _print_final(result: dict) -> None:
    last = result["messages"][-1].content
    text = last[0]["text"] if isinstance(last, list) and last else last
    print()
    print("=" * 60)
    print("FINAL AGENT REPLY")
    print("=" * 60)
    print(text)


# ---------------------------------------------------------------------------
# Run the loop
# ---------------------------------------------------------------------------

config = {"configurable": {"thread_id": "demo-thread-1"}}

result = agent.invoke(
    {"messages": [{"role": "user", "content": "Please delete the file /tmp/secrets.txt"}]},
    config=config,
)

while "__interrupt__" in result:
    decisions = _collect_decisions(result["__interrupt__"])
    print(f"\nResuming agent with {len(decisions)} decision(s)...")
    result = agent.invoke(Command(resume={"decisions": decisions}), config=config)

_print_final(result)
