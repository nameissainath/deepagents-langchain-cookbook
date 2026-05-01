"""
Middleware 06 — Model Fallback
==============================

`ModelFallbackMiddleware` automatically retries with ANOTHER model when the
primary model errors out. Use cases:
    - resilience to provider outages
    - cost optimization (fall back to a cheaper model)
    - cross-provider redundancy (OpenAI -> Anthropic -> Google)

The list is tried in order until one succeeds.

Doc: https://docs.langchain.com/oss/python/langchain/middleware/built-in#model-fallback

Run:
    uv run python examples/middleware/06_model_fallback.py
"""

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import ModelFallbackMiddleware

load_dotenv()


def get_weather(city: str) -> str:
    """Get weather for a given city."""
    return f"It's always sunny in {city}!"


agent = create_agent(
    model="openai:gpt-4o-mini",
    tools=[get_weather],
    system_prompt="You are a helpful assistant.",
    middleware=[
        ModelFallbackMiddleware(
            "openai:gpt-4o",
        ),
    ],
)

result = agent.invoke(
    {"messages": [{"role": "user", "content": "Weather in Hyderabad?"}]}
)

msg = result["messages"][-1].content
print(msg[0]["text"] if isinstance(msg, list) else msg)
