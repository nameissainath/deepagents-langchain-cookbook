"""
Middleware 08 — Todo List
=========================

`TodoListMiddleware` gives the agent a `write_todos` tool plus prompts that
teach it to PLAN multi-step tasks before acting. It's the same planning
behaviour DeepAgents bundles by default — here we attach it manually to a
plain `create_agent` so you can see it in isolation.

Doc: https://docs.langchain.com/oss/python/langchain/middleware/built-in#to-do-list

Run:
    uv run python examples/middleware/08_todo_list.py
"""

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import TodoListMiddleware

load_dotenv()


def get_weather(city: str) -> str:
    """Get weather for a given city."""
    return f"It's always sunny in {city}!"


def get_population(city: str) -> str:
    """Get a city population (mocked)."""
    pops = {"hyderabad": "10.2M", "bangalore": "13.6M", "mumbai": "21.7M"}
    return pops.get(city.lower(), "unknown")


agent = create_agent(
    model="openai:gpt-4o-mini",
    tools=[get_weather, get_population],
    system_prompt="You are a city research assistant. Plan your work before acting.",
    middleware=[TodoListMiddleware()],
)

result = agent.invoke(
    {"messages": [{"role": "user", "content": (
        "Compare Hyderabad and Bangalore: weather and population. "
        "Use a todo list."
    )}]}
)

print("=" * 60)
print("Todos written by the agent:")
print("=" * 60)
print(result.get("todos", "(no todos key in state)"))

print("\n" + "=" * 60)
print("Final reply:")
print("=" * 60)
msg = result["messages"][-1].content
print(msg[0]["text"] if isinstance(msg, list) else msg)
