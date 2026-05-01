"""
Middleware 14 — File Search
===========================

`FilesystemFileSearchMiddleware` registers two read-only tools the agent
can use to navigate your filesystem:

    glob_search   ->  pattern match (e.g. **/*.py)
    grep_search   ->  regex search inside files

Use cases:
    - code-aware agents (review, refactor, navigate)
    - large doc / log archives

Knobs:
    root_path        -> where to search
    use_ripgrep      -> falls back to Python regex if rg not installed
    max_file_size_mb -> skip huge files

Doc: https://docs.langchain.com/oss/python/langchain/middleware/built-in#file-search

Run:
    uv run python examples/middleware/14_file_search.py
"""

import pathlib
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import FilesystemFileSearchMiddleware

load_dotenv()

PROJECT_ROOT = str(pathlib.Path(__file__).resolve().parents[2])

agent = create_agent(
    model="openai:gpt-4o-mini",
    tools=[],
    system_prompt=(
        "You are a code search assistant. Use glob_search and grep_search "
        "to find files and code in the workspace."
    ),
    middleware=[
        FilesystemFileSearchMiddleware(
            root_path=PROJECT_ROOT,
            use_ripgrep=False,
            max_file_size_mb=10,
        ),
    ],
)

result = agent.invoke(
    {"messages": [{"role": "user", "content": (
        "List Python files in the examples folder, then show me which ones "
        "use 'create_deep_agent'."
    )}]}
)

msg = result["messages"][-1].content
print(msg[0]["text"] if isinstance(msg, list) else msg)
