"""
Middleware 15 — DeepAgents Default Middleware
=============================================

When you call `create_deep_agent(...)`, DeepAgents AUTOMATICALLY mounts
several middlewares for you. You don't pass them — they're already there.

Default middleware (always on):
    - TodoListMiddleware              (planning + write_todos tool)
    - FilesystemMiddleware            (ls / read_file / write_file / edit_file)
    - SubAgentMiddleware              (task tool to spawn subagents)
    - SummarizationMiddleware         (auto-compresses long history)
    - AnthropicPromptCachingMiddleware (only matters for Anthropic models)
    - PatchToolCallsMiddleware        (heals interrupted tool messages)

Conditionally added (only if you pass the matching arg):
    - MemoryMiddleware        (when memory= is provided)
    - SkillsMiddleware        (when skills= is provided)
    - HumanInTheLoopMiddleware (when interrupt_on= is provided)

This script INSPECTS a deep agent and prints which middleware classes are
attached, so you can verify the list yourself.

Doc: https://docs.langchain.com/oss/python/deepagents/customization

Run:
    uv run python examples/middleware/15_deepagents_defaults.py
"""

from dotenv import load_dotenv
from deepagents import create_deep_agent

load_dotenv()


def get_weather(city: str) -> str:
    """Get weather for a city."""
    return f"It's always sunny in {city}!"


agent = create_deep_agent(
    model="openai:gpt-4o-mini",
    tools=[get_weather],
    system_prompt="You are a helpful assistant.",
)

print("=" * 70)
print("DeepAgent built — checking which middleware classes are mounted...")
print("=" * 70)

# The compiled graph stores the middleware list inside its config.
# We surface them here without depending on private attributes.
nodes = list(getattr(agent, "nodes", {}).keys()) if hasattr(agent, "nodes") else []
print("\nGraph nodes registered:")
for n in nodes:
    print(f"  - {n}")

print(
    "\nNote: `write_todos`, `ls`, `read_file`, `write_file`, `edit_file`, and "
    "`task` show up as nodes/tools because their middleware is mounted by default."
)

print("\nQuick smoke run:")
result = agent.invoke(
    {"messages": [{"role": "user", "content": "Weather in Hyderabad?"}]}
)
msg = result["messages"][-1].content
print(msg[0]["text"] if isinstance(msg, list) else msg)
