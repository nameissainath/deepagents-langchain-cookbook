"""
Concept 01 — Your First Deep Agent
==================================

The simplest possible deep agent. Just 3 things:

    1. A tool   (a normal Python function)
    2. A model
    3. A system prompt

Run:
    uv run python examples/deepagents_basics/01_first_deep_agent.py
"""

from dotenv import load_dotenv
from deepagents import create_deep_agent

load_dotenv()


def get_weather(city: str) -> str:
    """Get weather for a given city."""
    return f"It's always sunny in {city}!"


agent = create_deep_agent(
    model="openai:gpt-4o-mini",
    tools=[get_weather],
    system_prompt="You are a helpful assistant.",
)


result = agent.invoke(
    {"messages": [{"role": "user", "content": "What is the weather in Hyderabad?"}]}
)

print(result["messages"][-1].content)
