"""
Middleware 13 — Context Editing
===============================

`ContextEditingMiddleware` keeps long conversations affordable by CLEARING
older tool results when the token count crosses a threshold, while
preserving the most recent N tool outputs.

Strategy used here: `ClearToolUsesEdit`
    trigger=N  -> token count that fires the edit
    keep=K     -> keep the K most recent tool results
    placeholder -> string used in place of cleared content

Doc: https://docs.langchain.com/oss/python/langchain/middleware/built-in#context-editing

Run:
    uv run python examples/middleware/13_context_editing.py
"""

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import ContextEditingMiddleware, ClearToolUsesEdit

load_dotenv()


def get_weather(city: str) -> str:
    """Get weather for a city."""
    return f"It's always sunny in {city}!"


agent = create_agent(
    model="openai:gpt-4o-mini",
    tools=[get_weather],
    system_prompt="You are a helpful assistant.",
    middleware=[
        ContextEditingMiddleware(
            edits=[
                ClearToolUsesEdit(
                    trigger=2000,
                    keep=3,
                    clear_tool_inputs=False,
                    placeholder="[cleared]",
                ),
            ],
        ),
    ],
)

result = agent.invoke(
    {"messages": [{"role": "user", "content": "Weather in Hyderabad?"}]}
)

msg = result["messages"][-1].content
print(msg[0]["text"] if isinstance(msg, list) else msg)
