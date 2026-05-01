"""
Middleware 07 — PII Detection
=============================

`PIIMiddleware` detects sensitive data (emails, credit cards, phone numbers,
custom regex patterns, etc.) and applies a strategy:

    "block"  -> raise exception
    "redact" -> replace with [REDACTED_<TYPE>]
    "mask"   -> partially mask (****1234)
    "hash"   -> deterministic hash

You can stack multiple instances for different PII types.

Doc: https://docs.langchain.com/oss/python/langchain/middleware/built-in#pii-detection

Run:
    uv run python examples/middleware/07_pii_detection.py
"""

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import PIIMiddleware

load_dotenv()


agent = create_agent(
    model="openai:gpt-4o-mini",
    tools=[],
    system_prompt="You are a helpful assistant. Be brief.",
    middleware=[
        PIIMiddleware("email", strategy="redact", apply_to_input=True),
        PIIMiddleware("credit_card", strategy="mask", apply_to_input=True),
    ],
)

user_msg = (
    "Hi, my email is alice@example.com and my credit card is "
    "4242-4242-4242-4242. Please confirm you received them."
)

result = agent.invoke({"messages": [{"role": "user", "content": user_msg}]})

print("=" * 60)
print("Sanitized user message that the model actually saw:")
print("=" * 60)
print(result["messages"][0].content)

print("\n" + "=" * 60)
print("Final reply:")
print("=" * 60)
msg = result["messages"][-1].content
print(msg[0]["text"] if isinstance(msg, list) else msg)
