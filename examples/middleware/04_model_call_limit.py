"""
Middleware 04 — Model Call Limit
================================

`ModelCallLimitMiddleware` caps how many times the LLM can be called.
Protects against:
    - infinite agent loops
    - runaway costs
    - aggressive testing budgets

Two knobs:
    run_limit    -> per `.invoke()` call
    thread_limit -> across an entire conversation thread (needs checkpointer)

Doc: https://docs.langchain.com/oss/python/langchain/middleware/built-in#model-call-limit

Run:
    uv run python examples/middleware/04_model_call_limit.py
"""

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv()


def get_weather(city: str) -> str:
    """Get weather for a given city."""
    return f"It's always sunny in {city}!"


agent = create_agent(
    model="openai:gpt-4o-mini",
    tools=[get_weather],
    system_prompt="You are a helpful assistant.",
    checkpointer=InMemorySaver(),
    middleware=[
        ModelCallLimitMiddleware(
            run_limit=3,
            thread_limit=10,
            exit_behavior="end",
        ),
    ],
)

config = {"configurable": {"thread_id": "demo-thread"}}
result = agent.invoke(
    {"messages": [{"role": "user", "content": "Weather in Hyderabad?"}]},
    config=config,
)

msg = result["messages"][-1].content
print(msg[0]["text"] if isinstance(msg, list) else msg)
