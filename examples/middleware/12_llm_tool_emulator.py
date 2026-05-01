"""
Middleware 12 — LLM Tool Emulator
=================================

`LLMToolEmulator` REPLACES real tool execution with LLM-generated fake
results. Useful for:
    - prototyping before tools exist
    - tests that should not hit real APIs
    - cost-free dev loops

By default it emulates ALL tools. You can pass `tools=[name1, name2]` to
emulate only specific ones.

Doc: https://docs.langchain.com/oss/python/langchain/middleware/built-in#llm-tool-emulator

Run:
    uv run python examples/middleware/12_llm_tool_emulator.py
"""

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import LLMToolEmulator

load_dotenv()


def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    raise RuntimeError("This should never run; the emulator must intercept it.")


def send_email(to: str, subject: str, body: str) -> str:
    """Send an email."""
    raise RuntimeError("This should never run; the emulator must intercept it.")


agent = create_agent(
    model="openai:gpt-4o-mini",
    tools=[get_weather, send_email],
    system_prompt="You are a helpful assistant.",
    middleware=[LLMToolEmulator(model="openai:gpt-4o-mini")],
)

result = agent.invoke(
    {"messages": [{"role": "user", "content": "What's the weather in Tokyo?"}]}
)

msg = result["messages"][-1].content
print(msg[0]["text"] if isinstance(msg, list) else msg)
