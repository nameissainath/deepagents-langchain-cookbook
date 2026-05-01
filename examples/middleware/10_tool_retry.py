"""
Middleware 10 — Tool Retry
==========================

`ToolRetryMiddleware` automatically retries a failing tool with exponential
backoff. Use cases:
    - flaky external APIs / network glitches
    - rate-limited services (429s)
    - building resilient production agents

Knobs:
    max_retries     -> attempts after the first failure
    backoff_factor  -> exponential growth multiplier
    initial_delay   -> first wait in seconds
    retry_on        -> tuple of exceptions to retry on

This example wires a tool that fails on its first 2 calls and succeeds on
the 3rd, so you can SEE the retry kick in.

Doc: https://docs.langchain.com/oss/python/langchain/middleware/built-in#tool-retry

Run:
    uv run python examples/middleware/10_tool_retry.py
"""

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import ToolRetryMiddleware

load_dotenv()


_attempts = {"n": 0}


def flaky_weather(city: str) -> str:
    """Mock weather tool that fails twice, then succeeds."""
    _attempts["n"] += 1
    print(f"[tool] flaky_weather attempt #{_attempts['n']}")
    if _attempts["n"] < 3:
        raise ConnectionError("simulated network failure")
    return f"It's always sunny in {city}!"


agent = create_agent(
    model="openai:gpt-4o-mini",
    tools=[flaky_weather],
    system_prompt="You are a weather assistant.",
    middleware=[
        ToolRetryMiddleware(
            max_retries=3,
            backoff_factor=1.0,
            initial_delay=0.1,
            retry_on=(ConnectionError,),
        ),
    ],
)

result = agent.invoke(
    {"messages": [{"role": "user", "content": "Weather in Hyderabad?"}]}
)

msg = result["messages"][-1].content
print("\nFINAL:", msg[0]["text"] if isinstance(msg, list) else msg)
