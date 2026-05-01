"""
Subagents 02 — CompiledSubAgent (wrap a LangGraph runnable)
==========================================================

A `CompiledSubAgent` lets you plug ANY compiled LangGraph runnable into a
deep agent as if it were a normal subagent. This is how you reuse:
    - a custom RAG pipeline
    - a tool-routing graph
    - a structured-output chain
    - any other LangGraph workflow

Required fields:
    name        - unique id
    description - used by the supervisor for routing
    runnable    - a compiled graph (must accept/return `messages` state)

Note: `create_agent(...)` from langchain already produces a runnable with the
right `messages` state, so it's the simplest thing to wrap.

Doc: https://docs.langchain.com/oss/python/deepagents/subagents#using-compiledsubagent

Run:
    uv run python examples/subagents/02_compiled_subagent.py
"""

from dotenv import load_dotenv
from deepagents import create_deep_agent, CompiledSubAgent
from langchain.agents import create_agent

load_dotenv()


def calculate(expression: str) -> str:
    """Evaluate a math expression like '2 + 2*5'."""
    try:
        return str(eval(expression, {"__builtins__": {}}))
    except Exception as exc:
        return f"error: {exc}"


calc_runnable = create_agent(
    model="openai:gpt-4o-mini",
    tools=[calculate],
    system_prompt=(
        "You are a math specialist. Use the `calculate` tool for every "
        "arithmetic question, then reply with just the number."
    ),
)

calc_subagent = CompiledSubAgent(
    name="calc-agent",
    description=(
        "Use this agent for ANY math / arithmetic question. "
        "It can evaluate Python-style expressions."
    ),
    runnable=calc_runnable,
)


agent = create_deep_agent(
    model="openai:gpt-4o-mini",
    tools=[],
    system_prompt=(
        "You are a helpful supervisor. Delegate math questions to "
        "calc-agent via the `task` tool."
    ),
    subagents=[calc_subagent],
)

result = agent.invoke(
    {"messages": [{"role": "user", "content": (
        "What is (12 * 7) + (100 / 4)? Use the calc agent."
    )}]}
)

msg = result["messages"][-1].content
print("=" * 60)
print("FINAL SUPERVISOR REPLY")
print("=" * 60)
print(msg[0]["text"] if isinstance(msg, list) else msg)
