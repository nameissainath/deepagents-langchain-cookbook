"""
Middleware 09 — LLM Tool Selector
=================================

`LLMToolSelectorMiddleware` uses a SMALL/CHEAP model to pre-pick which
tools are relevant for the current query, BEFORE handing them to the main
model. Use cases:
    - agents with 10+ tools (most are irrelevant per query)
    - reducing token usage / improving focus

Knobs:
    model           -> the cheap selector model
    max_tools       -> how many tools to keep
    always_include  -> tools that bypass selection

Doc: https://docs.langchain.com/oss/python/langchain/middleware/built-in#llm-tool-selector

Run:
    uv run python examples/middleware/09_llm_tool_selector.py
"""

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import LLMToolSelectorMiddleware

load_dotenv()


def get_weather(city: str) -> str:
    """Get weather for a city."""
    return f"It's always sunny in {city}!"


def get_population(city: str) -> str:
    """Get population of a city."""
    return f"Population of {city}: 10M"


def calculator(expression: str) -> str:
    """Evaluate a math expression."""
    return str(eval(expression, {"__builtins__": {}}))


def translate(text: str, target_lang: str) -> str:
    """Translate text."""
    return f"[{target_lang}] {text}"


def search(query: str) -> str:
    """Web search."""
    return f"Top result: {query}"


agent = create_agent(
    model="openai:gpt-4o-mini",
    tools=[get_weather, get_population, calculator, translate, search],
    system_prompt="You are a helpful assistant.",
    middleware=[
        LLMToolSelectorMiddleware(
            model="openai:gpt-4o-mini",
            max_tools=2,
        ),
    ],
)

result = agent.invoke(
    {"messages": [{"role": "user", "content": "What is 12 * 7?"}]}
)

msg = result["messages"][-1].content
print(msg[0]["text"] if isinstance(msg, list) else msg)
