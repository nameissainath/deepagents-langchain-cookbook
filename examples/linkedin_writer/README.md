# LinkedIn Writer — Skills + Memory + a Tool

A practical end-to-end DeepAgents example. The agent writes LinkedIn
posts in **your** voice using:

- **Skills** loaded from real `SKILL.md` files on disk (folder layout)
- **Memory** persisted to a real `profile.md` file (survives between runs)
- **A custom Python tool** that saves the finished post as a `.md` file

---

## Folder layout

```
examples/linkedin_writer/
├── README.md
├── 01_linkedin_writer_agent.py
└── _data/                              # the agent's sandbox
    ├── skills/
    │   ├── linkedin-post-formatter/
    │   │   └── SKILL.md                # Hook -> Context -> Body -> CTA rules
    │   └── hashtag-strategist/
    │       └── SKILL.md                # 3-tier 5-hashtag rule
    ├── memories/
    │   └── profile.md                  # name, tone, audience, topics covered
    └── drafts/                         # filled in at runtime
```

---

## Run it

```powershell
uv run python examples/linkedin_writer/01_linkedin_writer_agent.py
```

You should see:

1. The current contents of `profile.md`.
2. The tool calls the agent makes (`read_file`, `edit_file`, `save_post_draft`, ...).
3. The final post text.
4. The updated `profile.md` (a new topic appended).
5. A new `.md` draft inside `_data/drafts/`.

Re-run it — the agent picks up what it remembered last time and avoids
repeating topics.

---

## What to try

- **Edit a SKILL.md in VS Code** (e.g. change the post layout) and re-run.
  The agent uses your new rules with no Python change.
- **Add a third skill** (e.g. `comment-replier/SKILL.md`) by dropping a
  new folder under `_data/skills/`. The agent picks it up automatically.
- **Wipe `_data/memories/profile.md` back to `(unknown)`** to see the
  agent ask you for tone/audience again.

---

## Why this is the "click" example

Most of the agent's behavior lives in **markdown**, not Python:

| Want to change...        | Edit this file                               |
|--------------------------|----------------------------------------------|
| Post structure           | `_data/skills/linkedin-post-formatter/SKILL.md` |
| Hashtag strategy         | `_data/skills/hashtag-strategist/SKILL.md`   |
| What the agent knows about you | `_data/memories/profile.md`            |
| Add a new capability     | New folder under `_data/skills/`             |

Doc: <https://docs.langchain.com/oss/python/deepagents/overview>
