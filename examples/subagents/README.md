# Subagents — Concept by Concept

Subagents let a deep agent **delegate** specialised work to other agents via
the built-in `task` tool. Two big wins:

1. **Context isolation** — noisy intermediate work stays inside the subagent.
2. **Specialization** — each subagent has its own prompt, tools, and (optionally) model.

Official docs: <https://docs.langchain.com/oss/python/deepagents/subagents>

## Files (verified end-to-end)

Each script was run with `uv run python …` against a valid `OPENAI_API_KEY`.

| # | File | What it shows |
|---|------|----------------|
| 01 | `01_subagent_basics.py` | Two **dictionary subagents** (weather + population). Supervisor delegates via `task`. |
| 02 | `02_compiled_subagent.py` | Wrap a LangChain `create_agent(...)` runnable as a **`CompiledSubAgent`**. Plug in any LangGraph workflow. |
| 03 | `03_context_in_subagents.py` | `context_schema` + `ToolRuntime` — supervisor and subagent tools share a single `@dataclass` (user_id, session_id, per-subagent `researcher_max_depth`). |

## Why these three (and not 15+)

These three cover the **spine** of subagents:
- the canonical pattern (dict subagent),
- the “bring your own LangGraph” escape hatch (CompiledSubAgent),
- the production glue (runtime context propagation).

Other concepts (general-purpose override, skills inheritance, permissions,
`interrupt_on`, streaming `lc_agent_name`) are intentionally **not** in this
folder — they belong in their own focused folders or in a future capstone
example, so each topic stays distinct.

## Run any example

```powershell
uv run python examples/subagents/01_subagent_basics.py
uv run python examples/subagents/02_compiled_subagent.py
uv run python examples/subagents/03_context_in_subagents.py
```
