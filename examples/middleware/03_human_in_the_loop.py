"""
Middleware 03 — Human-in-the-Loop
=================================

`HumanInTheLoopMiddleware` PAUSES the agent before it executes a sensitive
tool call and waits for human approval / edit / rejection.

Required: a checkpointer (state must persist across the pause).

This script demonstrates the FIRST half of the loop: the agent stops at the
interrupt. To resume after a real-world pause, you would call
`agent.invoke(Command(resume=...), config=...)` from your UI/server.

Doc: https://docs.langchain.com/oss/python/langchain/middleware/built-in#human-in-the-loop

Run:
    uv run python examples/middleware/03_human_in_the_loop.py
"""

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv()


def read_email(email_id: str) -> str:
    """Read an email by id (safe operation)."""
    return f"Email {email_id}: Hi, can we meet tomorrow?"


def send_email(recipient: str, subject: str, body: str) -> str:
    """Send an email (sensitive — needs approval)."""
    return f"Email sent to {recipient} | subject={subject!r}"


agent = create_agent(
    model="openai:gpt-4o-mini",
    tools=[read_email, send_email],
    system_prompt="You are an email assistant.",
    checkpointer=InMemorySaver(),
    middleware=[
        HumanInTheLoopMiddleware(
            interrupt_on={
                "send_email": {"allowed_decisions": ["approve", "edit", "reject"]},
                "read_email": False,
            }
        ),
    ],
)

config = {"configurable": {"thread_id": "demo-thread-1"}}

result = agent.invoke(
    {"messages": [{"role": "user", "content": "Send an email to alice@x.com saying 'meeting at 5pm'."}]},
    config=config,
)

print("=" * 60)
print("Agent paused for approval (or finished if no sensitive call).")
print("=" * 60)
last = result["messages"][-1]
content = getattr(last, "content", str(last))
print(content[0]["text"] if isinstance(content, list) and content else content)

if "__interrupt__" in result:
    print("\n[INTERRUPT DETECTED] Pending tool calls awaiting human decision:")
    print(result["__interrupt__"])
