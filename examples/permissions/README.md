# Permissions

Control which paths the deep agent's **built-in filesystem tools**
(`ls`, `read_file`, `glob`, `grep`, `write_file`, `edit_file`) are
allowed to touch, using declarative rules.

## Rule shape

```python
FilesystemPermission(
    operations=["read", "write"],
    paths=["/workspace/**"],
    mode="allow" | "deny",
)
```

| Field        | Meaning |
|--------------|---------|
| `operations` | `"read"` covers ls/read_file/glob/grep. `"write"` covers write_file/edit_file. |
| `paths`      | Glob patterns. `**` is recursive, `{a,b}` alternates. |
| `mode`       | `"allow"` or `"deny"`. |

**Evaluation:** first-match-wins. Place specific rules **before** broad rules.
If no rule matches, the operation is **allowed** (permissive default).

## File

| # | File | Status | What it proves |
|---|------|--------|----------------|
| 01 | `01_workspace_isolation.py` | ✅ | `/workspace/**` allowed; `/etc/passwd` denied. Agent reports the denial honestly. |

## Common patterns

- **Sandbox the agent** to a single dir (allow `/workspace/**`, deny `/**`).
- **Read-only memory** for shared policies (deny writes to `/policies/**`).
- **Protect secrets** (deny `/workspace/.env` BEFORE allowing `/workspace/**`).

## Doc

<https://docs.langchain.com/oss/python/deepagents/permissions>

## Run

```powershell
uv run python examples/permissions/01_workspace_isolation.py
```
