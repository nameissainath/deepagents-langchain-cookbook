# DeepAgents — concept by concept

Hands-on examples for [LangChain DeepAgents](https://docs.langchain.com/oss/python/deepagents/overview).

Each concept lives in its own small `.py` file so you can learn one
idea at a time. Built with [`uv`](https://docs.astral.sh/uv/).

---

## What is what

| Layer       | What it gives you                                  |
|-------------|----------------------------------------------------|
| LangChain   | Models, tools, prompts, simple agents.             |
| LangGraph   | Durable runtime — state, streaming, persistence.   |
| DeepAgents  | Agent harness — planning, files, subagents, memory, permissions, skills, HITL. |

Use **DeepAgents** when the task is multi-step, long-running, or needs
planning + delegation.

---

## Repo layout

```
DeepAgents/
├── examples/
│   ├── deepagents_basics/      # first agent, tools, system prompt, why-deepagents
│   ├── middleware/             # 15 middleware examples + README
│   ├── subagents/              # sync subagents + README
│   ├── async_subagents/        # background subagents + README
│   ├── human_in_the_loop/      # interrupt_on for sensitive tools + README
│   ├── permissions/            # FilesystemPermission rules + README
│   ├── memory/                 # long-term memory + README
│   └── skills/                 # progressive disclosure skills + README
├── .env.example
├── .gitignore
├── pyproject.toml
├── README.md
└── uv.lock
```

---

## Quickstart

### 1. Install `uv`

```powershell
# Windows
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2. Clone + set up

```powershell
git clone https://github.com/<your-username>/DeepAgents.git
cd DeepAgents

uv venv
.venv\Scripts\activate
uv sync
```

### 3. Add your API keys

```powershell
copy .env.example .env
# open .env and fill in at least one provider key
```

### 4. Run any example

```powershell
uv run python examples/deepagents_basics/01_first_deep_agent.py
```

---

## What you'll learn

### Basics — `examples/deepagents_basics/`
- `why_deepagents.md` — LangChain vs LangGraph vs DeepAgents.
- `01_first_deep_agent.py` — your first agent in ~10 lines.
- `02_research_agent_tavily.py` — agent with a real web-search tool.
- `03_system_prompt.py` — steer behavior with a system prompt.

### Middleware — `examples/middleware/`
15 short scripts: custom middleware, summarization, HITL, model & tool
call limits, model fallback, PII detection, todo list, LLM tool
selector, retry, emulator, context editing, file search, and the
defaults `create_deep_agent` mounts for you. See
[`examples/middleware/README.md`](examples/middleware/README.md).

### Subagents — `examples/subagents/`
- `01_subagent_basics.py` — define subagents as dicts; supervisor delegates via the `task` tool.
- `02_compiled_subagent.py` — wrap any compiled LangGraph graph as a subagent.
- `03_context_in_subagents.py` — pass `context_schema` data to subagents and their tools.

### Async subagents — `examples/async_subagents/`
- `01_async_subagent_config.py` — `AsyncSubAgent` config; proves the 5 background-orchestration tools (`start/check/update/cancel/list_async_task`) get auto-mounted. (Running real background tasks needs a LangGraph deployment.)

### Human-in-the-loop — `examples/human_in_the_loop/`
- `01_interrupt_on_sensitive_tool.py` — interactive CLI: agent pauses on `delete_file`, you type approve / edit / reject, agent resumes.

### Permissions — `examples/permissions/`
- `01_workspace_isolation.py` — `FilesystemPermission` allows `/workspace/**`, denies everything else.

### Memory — `examples/memory/`
- `01_long_term_memory_across_threads.py` — cross-thread memory in `InMemoryStore` (RAM only).
- `02_memory_on_real_disk.py` — same, but persisted to a real file via `FilesystemBackend`. Survives between runs.

### Skills — `examples/skills/`
- `01_progressive_disclosure.py` — skills passed in at invoke-time.
- `02_skills_from_real_disk.py` — skills loaded from real `SKILL.md` files on disk; edit them in VS Code between runs.

---

## Requirements

- Python **3.12+**
- `uv`
- An API key for at least one provider (OpenAI / Anthropic / Google).

---

## Author

Sai
# deepagents-langchain-cookbook
