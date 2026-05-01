"""
Concept 02 — Research Agent with Tavily Search
==============================================

Same shape as concept 01, but the tool now hits the real web via Tavily.
This is the official DeepAgents Quickstart pattern.

Required keys in .env:
    OPENAI_API_KEY=...
    TAVILY_API_KEY=...    (free tier: https://tavily.com/)

Run:
    uv run python examples/deepagents_basics/02_research_agent_tavily.py
"""

import os
from typing import Literal

from dotenv import load_dotenv
from tavily import TavilyClient
from deepagents import create_deep_agent

load_dotenv()

tavily_client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])


def internet_search(
    query: str,
    max_results: int = 5,
    topic: Literal["general", "news", "finance"] = "general",
    include_raw_content: bool = False,
):
    """Run a web search."""
    return tavily_client.search(
        query,
        max_results=max_results,
        include_raw_content=include_raw_content,
        topic=topic,
    )


research_instructions = """You are an expert researcher. Your job is to conduct \
thorough research and then write a polished report.

You have access to an internet search tool as your primary means of gathering \
information.

## `internet_search`

Use this to run an internet search for a given query. You can specify the max \
number of results to return, the topic, and whether raw content should be included.
"""


agent = create_deep_agent(
    model="openai:gpt-4o-mini",
    tools=[internet_search],
    system_prompt=research_instructions,
)


result = agent.invoke(
    {"messages": [{"role": "user", "content": "What is langgraph?"}]}
)

print(result["messages"][-1].content)
