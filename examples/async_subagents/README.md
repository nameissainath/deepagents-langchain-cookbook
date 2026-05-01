# Async Subagents

> Preview feature in `deepagents>=0.5.0`. APIs may change.

## What problem they solve

Plain (sync) subagents **block the supervisor** until they finish:

```
User -> Supervisor -> [waits while subagent runs] -> User
```

Async subagents **return a task ID immediately** and run in the
background, so the supervisor stays free to chat:

```
User -> Supervisor -> launch(task_id) -> User keeps talking
                                       \
                                        background subagent runs
```

The supervisor can:

| Tool                | Purpose                                                |
|---------------------|--------------------------------------------------------|
| `start_async_task`  | Launch a new background task. Returns task_id at once. |
| `check_async_task`  | Get current status / result.                            |
| `update_async_task` | Send new instructions mid-flight (interrupts + restarts on the same thread). |
| `cancel_async_task` | Stop a running task.                                   |
| `list_async_tasks`  | Show all tracked tasks with live status.                |

These tools are added automatically by
`AsyncSubAgentMiddleware` whenever you pass any `AsyncSubAgent` to
`create_deep_agent(subagents=...)`.

## When to use

| Dimension          | Sync subagents                          | Async subagents                                        |
|--------------------|------------------------------------------|--------------------------------------------------------|
| Execution          | Supervisor blocks until subagent done    | Supervisor continues immediately                       |
| Mid-task updates   | Not possible                             | `update_async_task` injects new instructions           |
| Cancellation       | Not possible                             | `cancel_async_task`                                    |
| Best for           | Quick lookups where you want the answer now | Long-running parallelizable work (research, codegen) |

## File

| # | File | Status | What it proves |
|---|------|--------|----------------|
| 01 | `01_async_subagent_config.py` | ✅ (config-only) | Builds a supervisor with two `AsyncSubAgent` specs and confirms `AsyncSubAgentMiddleware` mounted all 5 orchestration tools (`start_/check_/update_/cancel_/list_async_task(s)`). |

## Why this folder is config-only

`AsyncSubAgent` calls **must** go through an Agent Protocol server —
either:

- **ASGI transport** (omit `url=`): subagents must be co-deployed in the
  same `langgraph.json`, run via `langgraph dev` or LangSmith Deployments.
- **HTTP transport** (`url="https://..."`): a remote Agent Protocol
  server, authenticated via `LANGSMITH_API_KEY` / `LANGGRAPH_API_KEY`.

A plain `python script.py` invocation has neither, so calling
`start_async_task` at runtime would fail. To make it actually run
background work locally:

```json
// langgraph.json
{
  "graphs": {
    "supervisor": "./supervisor.py:agent",
    "researcher": "./researcher.py:graph",
    "coder":      "./coder.py:graph"
  }
}
```

```powershell
langgraph dev --n-jobs-per-worker 10
```

For a full reference repo from LangChain, see
[`langchain-ai/async-deep-agents`](https://github.com/langchain-ai/async-deep-agents).

## Doc

<https://docs.langchain.com/oss/python/deepagents/async-subagents>

## Run

```powershell
uv run python examples/async_subagents/01_async_subagent_config.py
```
