"""
Middleware 11 — Model Retry
===========================

`ModelRetryMiddleware` retries failed MODEL CALLS (not tool calls).
Use cases:
    - transient 5xx / rate-limit errors from the LLM provider
    - flaky network on the model endpoint

Same knobs as ToolRetryMiddleware:
    max_retries / backoff_factor / initial_delay / retry_on / on_failure

Doc: https://docs.langchain.com/oss/python/langchain/middleware/built-in#model-retry

Run:
    uv run python examples/middleware/11_model_retry.py
"""

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import ModelRetryMiddleware

load_dotenv()


def get_weather(city: str) -> str:
    """Get weather for a city."""
    return f"It's always sunny in {city}!"


agent = create_agent(
    model="openai:gpt-4o-mini",
    tools=[get_weather],
    system_prompt="You are a helpful assistant.",
    middleware=[
        ModelRetryMiddleware(
            max_retries=2,
            backoff_factor=2.0,
            initial_delay=1.0,
        ),
    ],
)

result = agent.invoke(
    {"messages": [{"role": "user", "content": "Weather in Hyderabad?"}]}
)

msg = result["messages"][-1].content
print(msg[0]["text"] if isinstance(msg, list) else msg)
