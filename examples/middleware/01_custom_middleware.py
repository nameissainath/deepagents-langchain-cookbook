"""
Middleware 01 — Custom Middleware
=================================

Build YOUR OWN middleware by subclassing `AgentMiddleware`.
The two most common hooks are:

    before_model(state, runtime)   # runs before every LLM call
    after_model(state, runtime)    # runs after every LLM reply

Use cases:
    - logging / telemetry
    - injecting extra context into state
    - rewriting the last message
    - enforcing custom policies

Doc: https://docs.langchain.com/oss/python/deepagents/customization#custom-middleware

Run:
    uv run python examples/middleware/01_custom_middleware.py
"""

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import AgentMiddleware

load_dotenv()


class LoggingMiddleware(AgentMiddleware):
    """Prints a small banner before and after the model is called."""

    def before_model(self, state, runtime):
        n = len(state.get("messages", []))
        print(f"[LOG] -> calling model  (messages so far: {n})")
        return None

    def after_model(self, state, runtime):
        last = state["messages"][-1]
        preview = str(getattr(last, "content", ""))[:80]
        print(f"[LOG] <- model replied  (preview: {preview!r})")
        return None


def get_weather(city: str) -> str:
    """Get weather for a given city."""
    return f"It's always sunny in {city}!"


agent = create_agent(
    model="openai:gpt-4o-mini",
    tools=[get_weather],
    system_prompt="You are a helpful assistant.",
    middleware=[LoggingMiddleware()],
)


result = agent.invoke(
    {"messages": [{"role": "user", "content": "What is the weather in Hyderabad?"}]}
)

msg = result["messages"][-1].content
print("\nFINAL:", msg[0]["text"] if isinstance(msg, list) else msg)
