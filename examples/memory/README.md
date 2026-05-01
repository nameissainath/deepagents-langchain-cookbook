# Memory (long-term)

Make the agent **learn across conversations**. DeepAgents treats memory
as **files**: the agent reads/writes paths like `/memories/preferences.md`,
and a **backend** decides where those files actually live.

To survive across threads, route the `/memories/` path to a
`StoreBackend` backed by a LangGraph store (`InMemoryStore` for demos,
Postgres / LangSmith Store in production).

## Short-term vs long-term

| Type        | Lifetime           | How it's stored                                               |
|-------------|--------------------|---------------------------------------------------------------|
| Short-term  | Single thread      | Conversation messages + scratch files in `StateBackend`. Auto. |
| Long-term   | Across threads     | Files routed through `StoreBackend` to a persistent store.    |

This folder demonstrates **long-term** memory. Short-term memory is
already automatic — every example in this repo uses it for free.

## Files

| # | File | Status | What it proves |
|---|------|--------|----------------|
| 01 | `01_long_term_memory_across_threads.py` | ✅ | Thread A teaches a preference → agent calls `edit_file`. Thread B (NEW thread) reads memory and adapts its answer. Storage = `InMemoryStore` (RAM, gone after the script). |
| 02 | `02_memory_on_real_disk.py` | ✅ | Same idea, but storage = `FilesystemBackend(root_dir=...)`. After the run you can open the actual file on your disk at `examples/memory/_data/memories/preferences.md` — re-running the script shows the agent reading what it wrote last time. |

> **Tip for students:** open `examples/memory/_data/memories/preferences.md`
> in VS Code after running script 02. You'll literally see the file the
> agent updated. The `_data/` folder is `.gitignore`d so it won't be
> committed.

## Important gotcha — store keys

`StoreBackend(routes={"/memories/": ...})` **strips the route prefix**
before storing. So when the agent writes to
`/memories/preferences.md`, the actual store key inside the namespace
is `/preferences.md`. Seed your store with that **stripped** key.

```python
store.put(("user-alice",), "/preferences.md", create_file_data("..."))
```

## Scopes (where to put the namespace)

| Scope        | namespace lambda                                         | Use when                                |
|--------------|----------------------------------------------------------|-----------------------------------------|
| **Per-user** | `lambda rt: (rt.server_info.user.identity,)`             | Personal preferences, history.          |
| **Per-agent**| `lambda rt: (rt.server_info.assistant_id,)`              | Agent persona shared across all users.  |
| **Per-org**  | `lambda rt: (rt.context.org_id,)`                        | Compliance / policy memory (read-only). |

In this demo we hardcode `("user-alice",)` so it runs locally without a
deployment.

## Doc

<https://docs.langchain.com/oss/python/deepagents/memory>

## Run

```powershell
uv run python examples/memory/01_long_term_memory_across_threads.py
uv run python examples/memory/02_memory_on_real_disk.py
```
