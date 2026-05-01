"""
Skills 02 — Load skills from REAL disk
======================================

In example 01 we passed SKILL.md content into the agent's state at
invoke-time. Here we keep skill files as ACTUAL files on disk under

    examples/skills/_data/skills/<skill-name>/SKILL.md

and point the agent at them via `FilesystemBackend(root_dir=...)`.

This is the production-friendly pattern:

  - Designers / domain experts can edit SKILL.md in VS Code.
  - Skills are version-controlled in git.
  - The agent picks them up automatically on the next run.

The script ALSO writes the SKILL.md files for you the first time so
nothing is hidden. Open the folder in your file explorer after the
first run — you'll see a real SKILL.md you can edit.

Doc: https://docs.langchain.com/oss/python/deepagents/skills

Run:
    uv run python examples/skills/02_skills_from_real_disk.py
"""

from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import AIMessage

from deepagents import create_deep_agent
from deepagents.backends.filesystem import FilesystemBackend

load_dotenv()


ROOT = Path(__file__).parent / "_data"
SKILLS_DIR = ROOT / "skills"


SKILL_FILES = {
    "recipe-formatter/SKILL.md": """---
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
""",
    "citation-style/SKILL.md": """---
name: citation-style
description: REQUIRED whenever the user asks how to cite a paper or asks about a citation format (APA, MLA, IEEE, Chicago, etc.). Read this skill FIRST and follow its strict Style/Pattern/Example layout.
---

# citation-style

For any citation question, format the answer like:

    Style:    <APA / MLA / IEEE / etc.>
    Pattern:  <the exact pattern with placeholders>
    Example:  <one filled-in example>

Be terse. No prose.
""",
}


for rel_path, content in SKILL_FILES.items():
    full = SKILLS_DIR / rel_path
    full.parent.mkdir(parents=True, exist_ok=True)
    if not full.exists():
        full.write_text(content, encoding="utf-8")


print("Skill files now live on real disk at:")
for rel_path in SKILL_FILES:
    print(f"  {SKILLS_DIR / rel_path}")
print("(open them in VS Code — students can EDIT them between runs.)\n")


agent = create_deep_agent(
    model="openai:gpt-4o-mini",
    skills=["/skills/"],
    system_prompt=(
        "You are a helpful assistant.\n\n"
        "You have skills available under /skills/. BEFORE answering ANY user "
        "request, scan the listed skill descriptions. If even one matches "
        "the task, you MUST call read_file on that skill's SKILL.md and "
        "follow its instructions exactly — including its output layout."
    ),
    backend=FilesystemBackend(root_dir=str(ROOT), virtual_mode=True),
)


def run(question: str):
    print("=" * 60)
    print(f"USER: {question}")
    print("=" * 60)
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})

    print("\n[ tool calls the agent made ]")
    for m in result["messages"]:
        if isinstance(m, AIMessage) and m.tool_calls:
            for tc in m.tool_calls:
                print(f"  -> {tc['name']}({tc['args']})")

    final = result["messages"][-1].content
    print("\n[ final reply ]")
    print(final[0]["text"] if isinstance(final, list) else final)
    print()


run("Give me a 5-minute scrambled eggs recipe.")
run("How do I cite a journal paper in APA?")
