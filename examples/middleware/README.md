# Middleware — Concept by Concept

Middleware lets you **hook into the agent's execution loop** to log, modify,
control, or augment what the agent does at each step.

This folder mirrors the official docs:
- [DeepAgents customization → custom middleware](https://docs.langchain.com/oss/python/deepagents/customization#custom-middleware)
- [LangChain prebuilt middleware](https://docs.langchain.com/oss/python/langchain/middleware/built-in)
- [DeepAgents context engineering → summarization](https://docs.langchain.com/oss/python/deepagents/context-engineering#summarization)

## Why these examples use `create_agent` (not `create_deep_agent`)

`create_deep_agent` already mounts several middlewares by default
(`TodoListMiddleware`, `FilesystemMiddleware`, `SubAgentMiddleware`,
`SummarizationMiddleware`, `AnthropicPromptCachingMiddleware`,
`PatchToolCallsMiddleware`).

If you re-add one of those, you get:

```
AssertionError: Please remove duplicate middleware instances.
```

To **isolate one middleware at a time** for teaching, we use the lower-level
`create_agent` from LangChain. This way each file demonstrates exactly **one**
middleware with no hidden defaults.

## Files (verified end-to-end)

Each script was run with `uv run python …` against a valid `OPENAI_API_KEY`
in `.env`. Status below means that run completed without errors for that file.

| # | File | Status | What it shows |
|---|------|--------|----------------|
| 01 | `01_custom_middleware.py` | ✅ | `LoggingMiddleware` traces every model call (before / after hooks). |
| 02 | `02_summarization.py` | ✅ | `SummarizationMiddleware` with `trigger` / `keep` (token-aware compression). |
| 03 | `03_human_in_the_loop.py` | ✅ | `HumanInTheLoopMiddleware` pauses on sensitive tools; prints pending `action_requests`. |
| 04 | `04_model_call_limit.py` | ✅ | `ModelCallLimitMiddleware` caps LLM calls per run / thread (needs checkpointer). |
| 05 | `05_tool_call_limit.py` | ✅ | `ToolCallLimitMiddleware` — global + per-tool quotas. |
| 06 | `06_model_fallback.py` | ✅ | `ModelFallbackMiddleware` — alternate model if primary fails. |
| 07 | `07_pii_detection.py` | ✅ | `PIIMiddleware` — email redacted, credit card masked (`****-****-****-4242`). |
| 08 | `08_todo_list.py` | ✅ | `TodoListMiddleware` — agent writes todos (state shows completed items). |
| 09 | `09_llm_tool_selector.py` | ✅ | `LLMToolSelectorMiddleware` — cheap model narrows many tools to a subset. |
| 10 | `10_tool_retry.py` | ✅ | `ToolRetryMiddleware` — flaky tool retries with backoff (attempts visible). |
| 11 | `11_model_retry.py` | ✅ | `ModelRetryMiddleware` — retries transient model API failures. |
| 12 | `12_llm_tool_emulator.py` | ✅ | `LLMToolEmulator` — **must** pass `model="openai:gpt-4o-mini"` here; default emulator model may require another provider’s API key. |
| 13 | `13_context_editing.py` | ✅ | `ContextEditingMiddleware` + `ClearToolUsesEdit` — trim old tool outputs. |
| 14 | `14_file_search.py` | ✅ | `FilesystemFileSearchMiddleware` — Glob + Grep over `PROJECT_ROOT`. |
| 15 | `15_deepagents_defaults.py` | ✅ | `create_deep_agent` — inspect graph nodes; smoke invoke (defaults include todo / patch middleware hooks). |

### Not included here

- **`FilesystemMiddleware`** (virtual filesystem for context) and **`SubAgentMiddleware`** are covered in DeepAgents defaults and have dedicated topics outside this folder; see official [Filesystem middleware](https://docs.langchain.com/oss/python/langchain/middleware/built-in#filesystem-middleware) and [Subagent](https://docs.langchain.com/oss/python/langchain/middleware/built-in#subagent).

> **`ShellToolMiddleware`** is intentionally omitted — it relies on `/bin/bash`
> and POSIX paths, which do not work cleanly on Windows without WSL/Docker.
> See the [Shell tool](https://docs.langchain.com/oss/python/langchain/middleware/built-in#shell-tool) docs.

## Run any example

```powershell
uv run python examples/middleware/01_custom_middleware.py
```
