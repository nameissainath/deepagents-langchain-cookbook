"""
LinkedIn Writer — Skills + Memory + a Tool, all in one
======================================================

A practical end-to-end DeepAgents example. The agent:

  1. READS its memory file (/memories/profile.md) to recall who you are.
  2. READS the right SKILL.md from /skills/ to learn HOW to format the post.
  3. DRAFTS a LinkedIn post in your tone.
  4. SAVES the post as a real .md file in _data/drafts/ (custom tool).
  5. UPDATES /memories/profile.md so it doesn't repeat topics next time.

Why this matters:
  - The agent's BEHAVIOR lives in markdown (SKILL.md + profile.md), not Python.
  - Edit the SKILL.md files in VS Code and the next run uses the new rules.
  - Memory survives between runs because we use FilesystemBackend.

Folder it creates / uses:
  examples/linkedin_writer/_data/
    skills/linkedin-post-formatter/SKILL.md
    skills/hashtag-strategist/SKILL.md
    memories/profile.md
    drafts/<timestamp>-<slug>.md   <-- written by the agent

Doc: https://docs.langchain.com/oss/python/deepagents/overview

Run:
    uv run python examples/linkedin_writer/01_linkedin_writer_agent.py
"""

from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, ToolMessage

from deepagents import create_deep_agent
from deepagents.backends.filesystem import FilesystemBackend

load_dotenv()


ROOT = Path(__file__).parent / "_data"
DRAFTS_DIR = ROOT / "drafts"
DRAFTS_DIR.mkdir(parents=True, exist_ok=True)


def save_post_draft(topic: str, content: str) -> str:
    """Save a finished LinkedIn post draft to disk and return the path.

    Args:
        topic: Short slug for the post (used in the filename).
        content: The full post text (post body + hashtag line).
    """
    slug = "-".join(topic.lower().split())[:40] or "post"
    stamp = datetime.now().strftime("%Y%m%d-%H%M")
    path = DRAFTS_DIR / f"{stamp}-{slug}.md"
    path.write_text(content, encoding="utf-8")
    return f"Saved to {path}"


SYSTEM_PROMPT = """You are a LinkedIn ghostwriter for ONE specific user.

Workflow — do these IN ORDER on every turn:

1. read_file("/memories/profile.md") to recall the user's name, tone,
   audience, and topics already covered.
2. Scan /skills/. For ANY post-writing request you MUST:
     - read_file("/skills/linkedin-post-formatter/SKILL.md")
     - read_file("/skills/hashtag-strategist/SKILL.md")
   Then follow both skills exactly.
3. Draft the post in the user's tone. Avoid topics already in the profile.
4. Call the tool save_post_draft(topic, content) with the FINAL post
   (post body + hashtag line). Use a short kebab-case topic.
5. Update /memories/profile.md via edit_file: append the new topic to the
   "Topics already covered" line.
6. Reply with the final post text and the saved file path.

If a profile field reads "(unknown)", ask the user once for it, then update
profile.md before drafting.
"""


agent = create_deep_agent(
    model="openai:gpt-4o-mini",
    tools=[save_post_draft],
    skills=["/skills/"],
    memory=["/memories/profile.md"],
    system_prompt=SYSTEM_PROMPT,
    backend=FilesystemBackend(root_dir=str(ROOT), virtual_mode=True),
)


PROFILE_FILE = ROOT / "memories" / "profile.md"
print(f"Memory file lives on disk at:\n  {PROFILE_FILE}")
print("Current contents BEFORE this run:\n---")
print(PROFILE_FILE.read_text(encoding="utf-8"))
print("---\n")


user_request = (
    "Write me a LinkedIn post about how I built a DeepAgents example "
    "that combines skills and memory in one folder. "
    "My name is Sai. Tone: casual-technical. Audience: junior AI devs."
)

result = agent.invoke({"messages": [{"role": "user", "content": user_request}]})


print("Tool calls the agent actually made:")
for m in result["messages"]:
    if isinstance(m, AIMessage) and m.tool_calls:
        for tc in m.tool_calls:
            args_short = {
                k: (str(v)[:80] + "...") if isinstance(v, str) and len(str(v)) > 80 else v
                for k, v in tc["args"].items()
            }
            print(f"  -> {tc['name']}({args_short})")
    if isinstance(m, ToolMessage):
        text = m.content if isinstance(m.content, str) else str(m.content)
        print(f"  <- {m.name}: {text[:120]}")


final = result["messages"][-1].content
print("\nAGENT REPLY:")
print(final[0]["text"] if isinstance(final, list) else final)


print("\nContents AFTER this run:\n---")
print(PROFILE_FILE.read_text(encoding="utf-8"))
print("---")

drafts = sorted(DRAFTS_DIR.glob("*.md"))
if drafts:
    print(f"\nLatest draft saved: {drafts[-1]}")

print("\nRe-run this script to see the agent skip topics it already covered.")
