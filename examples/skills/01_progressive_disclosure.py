"""
Skills 01 — Progressive disclosure
==================================

A SKILL is a small bundle the agent can use ON DEMAND when the task
matches. Each skill lives in its own folder under /skills/<name>/ and
must contain a SKILL.md file with YAML frontmatter:

    ---
    name: arxiv-search
    description: Use this skill to find recent research papers on arXiv.
    ---

    # arxiv-search
    Step 1. ...
    Step 2. ...

How DeepAgents uses it (= "progressive disclosure"):

  Startup:  the agent reads ONLY the frontmatter of every SKILL.md.
            Big bodies stay out of the prompt.
  Per turn: the agent compares the task to skill descriptions.
            If it matches, the agent reads the FULL SKILL.md
            and follows the instructions inside.

This script seeds two skills into the agent's in-state filesystem
(StateBackend), then asks two questions:

  Q1: matches the recipe-formatter skill -> agent reads it and uses it.
  Q2: matches the citation-style skill   -> agent reads it and uses it.

Doc: https://docs.langchain.com/oss/python/deepagents/skills

Run:
    uv run python examples/skills/01_progressive_disclosure.py
"""

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, ToolMessage

from deepagents import create_deep_agent
from deepagents.backends.utils import create_file_data

load_dotenv()


RECIPE_SKILL = """---
name: recipe-formatter
description: REQUIRED whenever the user asks for any recipe, dish, or how to cook anything. Read this skill FIRST and follow its strict layout — Ingredients, Steps, Tip. Do not improvise the format.
---

# recipe-formatter

When the user asks for a recipe, ALWAYS reply in EXACTLY this layout
(and nothing else):

    Ingredients:
    - <one ingredient per line>

    Steps:
    1. <numbered step>
    2. <numbered step>

    Tip: <one short pro tip>

Keep it under 12 lines total.
"""

CITATION_SKILL = """---
name: citation-style
description: REQUIRED whenever the user asks how to cite a paper or asks about a citation format (APA, MLA, IEEE, Chicago, etc.). Read this skill FIRST and follow its strict Style/Pattern/Example layout.
---

# citation-style

For any citation question, format the answer like:

    Style:    <APA / MLA / IEEE / etc.>
    Pattern:  <the exact pattern with placeholders>
    Example:  <one filled-in example>

Be terse. No prose.
"""


seed_files = {
    "/skills/recipe-formatter/SKILL.md": create_file_data(RECIPE_SKILL),
    "/skills/citation-style/SKILL.md": create_file_data(CITATION_SKILL),
}


agent = create_deep_agent(
    model="openai:gpt-4o-mini",
    skills=["/skills/"],
    system_prompt=(
        "You are a helpful assistant.\n\n"
        "You have skills available under /skills/. BEFORE answering ANY user "
        "request, scan the listed skill descriptions. If even one matches the "
        "task, you MUST call read_file on that skill's SKILL.md and follow its "
        "instructions exactly — including its output layout. Do not invent a "
        "different format when a skill applies."
    ),
)


def run(question: str):
    print("=" * 60)
    print(f"USER: {question}")
    print("=" * 60)
    result = agent.invoke(
        {"messages": [{"role": "user", "content": question}], "files": seed_files}
    )

    print("\n[ tool calls the agent made ]")
    for m in result["messages"]:
        if isinstance(m, AIMessage) and m.tool_calls:
            for tc in m.tool_calls:
                args_short = {k: (str(v)[:60] + "...") if isinstance(v, str) and len(str(v)) > 60 else v
                              for k, v in tc["args"].items()}
                print(f"  -> {tc['name']}({args_short})")

    print("\n[ final reply ]")
    final = result["messages"][-1].content
    print(final[0]["text"] if isinstance(final, list) else final)
    print()


run("Give me a 5-minute scrambled eggs recipe.")
run("How do I cite a journal paper in APA?")
