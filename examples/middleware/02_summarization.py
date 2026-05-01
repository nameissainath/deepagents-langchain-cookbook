"""
Middleware 02 — Summarization
=============================

`SummarizationMiddleware` automatically condenses old messages once the
conversation grows past a threshold, so the agent never blows past the
context window.

Trigger formats:
    ("tokens",   N)   -> when total tokens >= N
    ("messages", N)   -> when message count >= N
    ("fraction", 0.8) -> when 80% of model context window is used

Keep formats:
    ("messages", N)   -> keep the most recent N messages
    ("tokens",   N)   -> keep last N tokens
    ("fraction", 0.3) -> keep last 30% of context window

Doc: https://docs.langchain.com/oss/python/langchain/middleware/built-in#summarization

Run:
    uv run python examples/middleware/02_summarization.py
"""

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import SummarizationMiddleware

load_dotenv()


def get_weather(city: str) -> str:
    """Get weather for a given city."""
    return f"It's always sunny in {city}!"


agent = create_agent(
    model="openai:gpt-4o-mini",
    tools=[get_weather],
    system_prompt="You are a helpful assistant.",
    middleware=[
        SummarizationMiddleware(
            model="openai:gpt-4o-mini",
            trigger=("tokens", 4000),
            keep=("messages", 20),
        ),
    ],
)

result = agent.invoke(
    {"messages": [{"role": "user", "content": "Weather in Hyderabad?"}]}
)

msg = result["messages"][-1].content
print(msg[0]["text"] if isinstance(msg, list) else msg)
