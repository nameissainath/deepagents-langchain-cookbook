# Human-in-the-Loop (HITL)

Pause the deep agent **before** sensitive tool calls so a human can
**approve**, **edit**, or **reject** the action.

## How it works

1. You set `interrupt_on={"tool_name": True | False | {...}}` on
   `create_deep_agent`.
2. You provide a **checkpointer** (`InMemorySaver` / `MemorySaver` /
   Postgres / etc.) so the run can pause and resume.
3. When the model decides to call a flagged tool, the run **pauses** and
   `agent.invoke(...)` returns with `result["__interrupt__"]` describing
   the pending tool call.
4. Your UI shows that to a human. The human replies with a `decision`
   (`approve` / `edit` / `reject` / `respond`).
5. You resume with `agent.invoke(Command(resume={"decisions": [...]}), config=config)`.

## File

| # | File | Status | What it shows |
|---|------|--------|----------------|
| 01 | `01_interrupt_on_sensitive_tool.py` | ✅ | `delete_file` triggers interrupt; `read_file` runs without interruption. **Interactive CLI demo** — prompts you in the terminal for `approve` / `edit` / `reject`, then resumes the agent with your decision via `Command(resume=...)`. |

## Allowed decisions

| Value      | Meaning |
|------------|---------|
| `approve`  | Run the tool with the original args. |
| `edit`     | Modify the args, then run. |
| `reject`   | Skip the tool call entirely. |
| `respond`  | Return the human's text directly as the tool result. |

You can constrain which are allowed per-tool via
`{"allowed_decisions": ["approve", "reject"]}`.

## Doc

<https://docs.langchain.com/oss/python/deepagents/human-in-the-loop>

## Run

```powershell
uv run python examples/human_in_the_loop/01_interrupt_on_sensitive_tool.py
```
