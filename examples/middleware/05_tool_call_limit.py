"""
Middleware 05 — Tool Call Limit
===============================

`ToolCallLimitMiddleware` caps how often tools are invoked.
Use cases:
    - stop the agent from spamming an expensive search API
    - per-tool quotas (e.g. "max 3 search calls per turn")
    - global ceilings across all tools

You can stack MULTIPLE instances:
    - one global   (no `tool_name`)
    - one per tool (`tool_name="search"`)

Doc: https://docs.langchain.com/oss/python/langchain/middleware/built-in#tool-call-limit

Run:
    uv run python examples/middleware/05_tool_call_limit.py
"""

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import ToolCallLimitMiddleware

load_dotenv()


def search(query: str) -> str:
    """Mock search."""
    return f"Top result for {query!r}: 'Hello World'"


def calculator(expression: str) -> str:
    """Tiny calculator."""
    try:
        return str(eval(expression, {"__builtins__": {}}))
    except Exception as e:
        return f"error: {e}"


agent = create_agent(
    model="openai:gpt-4o-mini",
    tools=[search, calculator],
    system_prompt="You are a helpful assistant.",
    middleware=[
        ToolCallLimitMiddleware(run_limit=5),
        ToolCallLimitMiddleware(tool_name="search", run_limit=2),
    ],
)

result = agent.invoke(
    {"messages": [{"role": "user", "content": "What is 2+2?"}]}
)

msg = result["messages"][-1].content
print(msg[0]["text"] if isinstance(msg, list) else msg)
