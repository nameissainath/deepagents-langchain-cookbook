"""
Subagents 01 — Basics (dictionary subagent + task tool)
=======================================================

A subagent is a SPECIALIST that the supervisor delegates to via the built-in
`task` tool. Two big wins:

    1. Context isolation — the noisy intermediate work stays inside the
       subagent. The supervisor only sees the final answer.
    2. Specialization   — each subagent has its own prompt, tools, and
       (optionally) its own model.

Define a subagent as a DICTIONARY with these required keys:
    name           - unique id (the supervisor calls task(name=...))
    description    - WHAT this subagent does (used for routing)
    system_prompt  - HOW it should behave
    tools          - (optional) tools available to this subagent

Doc: https://docs.langchain.com/oss/python/deepagents/subagents

Run:
    uv run python examples/subagents/01_subagent_basics.py
"""

from dotenv import load_dotenv
from deepagents import create_deep_agent

load_dotenv()


def get_weather(city: str) -> str:
    """Get weather for a city."""
    return f"It's always sunny in {city}!"


def get_population(city: str) -> str:
    """Get city population."""
    pops = {"hyderabad": "10.2M", "bangalore": "13.6M", "mumbai": "21.7M"}
    return pops.get(city.lower(), "unknown")


weather_agent = {
    "name": "weather-agent",
    "description": (
        "Use this agent to look up the CURRENT WEATHER of any city. "
        "It only handles weather questions."
    ),
    "system_prompt": (
        "You are a weather specialist. Use the get_weather tool exactly once "
        "for the requested city, then reply in one short sentence."
    ),
    "tools": [get_weather],
}

population_agent = {
    "name": "population-agent",
    "description": (
        "Use this agent to look up the POPULATION of any city. "
        "It does not answer weather questions."
    ),
    "system_prompt": (
        "You are a city demographics specialist. Use get_population once, "
        "then reply with just the number."
    ),
    "tools": [get_population],
}


agent = create_deep_agent(
    model="openai:gpt-4o-mini",
    tools=[],
    system_prompt=(
        "You are a city research supervisor. For any question, DELEGATE to "
        "the right subagent using the `task` tool — never answer directly."
    ),
    subagents=[weather_agent, population_agent],
)

result = agent.invoke(
    {"messages": [{"role": "user", "content": (
        "I want a quick city brief on Hyderabad: weather AND population."
    )}]}
)

msg = result["messages"][-1].content
print("=" * 60)
print("FINAL SUPERVISOR REPLY")
print("=" * 60)
print(msg[0]["text"] if isinstance(msg, list) else msg)
