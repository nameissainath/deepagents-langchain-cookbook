"""
Concept 03 — System Prompt
==========================

The `system_prompt` is the most powerful steering wheel you have.
It tells the agent:

    1. WHO it is        (role, persona)
    2. WHAT it can do   (which tools, when to use them)
    3. HOW to respond   (format, tone, length)

DeepAgents already ships with a built-in default prompt that teaches the model
how to use `write_todos`, `read_file`, `task`, etc. Whatever you put in
`system_prompt` is APPENDED to that default — so you only describe your
domain, not how to use the built-in tools.

Run:
    uv run python examples/deepagents_basics/03_system_prompt.py
"""

from dotenv import load_dotenv
from deepagents import create_deep_agent

load_dotenv()


def get_stock_price(ticker: str) -> str:
    """Get the latest stock price for a ticker symbol (e.g. AAPL, TSLA)."""
    fake_prices = {"AAPL": 232.50, "TSLA": 421.10, "GOOGL": 198.30}
    return f"{ticker.upper()} = ${fake_prices.get(ticker.upper(), 100.0)}"


finance_analyst_prompt = """You are a senior financial analyst.

Your job is to answer investment questions clearly and responsibly.

## Tools you have
- `get_stock_price`: returns the current price for a ticker symbol.
   Always call this tool when the user mentions any company or ticker —
   never guess a price from memory.

## How to respond
- Start with a one-line summary.
- Then a short bullet-point breakdown.
- End with a disclaimer: "This is not financial advice."
- Keep responses under 150 words.
"""


agent = create_deep_agent(
    model="openai:gpt-4o-mini",
    tools=[get_stock_price],
    system_prompt=finance_analyst_prompt,
)


result = agent.invoke(
    {"messages": [{"role": "user", "content": "Should I look at Apple and Tesla today?"}]}
)

msg = result["messages"][-1].content
print(msg[0]["text"] if isinstance(msg, list) else msg)
