# Skills

A **skill** is a small reusable bundle that gives the agent a
specialized capability or formatting style. Each skill is a folder
under `/skills/<name>/` containing at least a `SKILL.md` file with YAML
frontmatter:

```md
---
name: recipe-formatter
description: REQUIRED whenever the user asks for a recipe...
---

# recipe-formatter

When the user asks for a recipe, ALWAYS reply in this layout:

    Ingredients:
    - ...

    Steps:
    1. ...

    Tip: ...
```

## Progressive disclosure

This is the key idea:

1. **At startup** the agent only sees the **frontmatter** of every
   `SKILL.md` (just `name` + `description`). Skill bodies stay out of
   the prompt — context window stays cheap.
2. **Per turn** the agent compares the user's request to the skill
   descriptions. If there's a match, the agent **calls `read_file`** on
   the matching `SKILL.md` and follows its instructions.
3. The skill folder may also contain helper scripts, templates, or
   reference docs — the agent reads them on demand if `SKILL.md`
   points to them.

This keeps token cost low until a skill is actually needed.

## Files

| # | File | Status | What it proves |
|---|------|--------|----------------|
| 01 | `01_progressive_disclosure.py` | ✅ | Two skills seeded into the agent's in-state filesystem (`StateBackend`). Q1 (recipe) → agent reads `recipe-formatter/SKILL.md` → output in skill's layout. Q2 (APA citation) → agent reads `citation-style/SKILL.md` → output in skill's layout. |
| 02 | `02_skills_from_real_disk.py` | ✅ | Same two skills, but stored as ACTUAL FILES on disk under `examples/skills/_data/skills/<name>/SKILL.md`. Agent loads them via `FilesystemBackend`. Open the SKILL.md files in VS Code, edit them, re-run — the agent picks up your changes. |

> **Tip for students:** after running script 02, open
> `examples/skills/_data/skills/recipe-formatter/SKILL.md` in VS Code,
> change the layout (e.g. add a "Servings:" line at the top), and re-run
> — the agent will now follow your edited skill. The `_data/` folder is
> `.gitignore`d.

## Tips for writing good skill descriptions

- Be SPECIFIC: "REQUIRED whenever the user asks for X" beats "Helps with X".
- Mention concrete trigger words (e.g. "APA, MLA, IEEE").
- The frontmatter description is **all the agent sees** until it
  decides to read the body — so make it earn the read.

## Skills vs Memory

| Skills (`/skills/`)                              | Memory (`/memories/`)                        |
|---------------------------------------------------|----------------------------------------------|
| Read **on demand** when the task matches.         | Loaded **at startup** into the system prompt.|
| Procedural — *how to do X*.                       | Semantic — *facts / preferences*.             |
| Usually developer-defined, often read-only.       | Often user-scoped and writable.               |

## Doc

<https://docs.langchain.com/oss/python/deepagents/skills>

## Run

```powershell
uv run python examples/skills/01_progressive_disclosure.py
uv run python examples/skills/02_skills_from_real_disk.py
```
