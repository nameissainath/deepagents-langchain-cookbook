"""
LinkedIn Writer 02 — Interactive command-line chat
==================================================

Same agent as `01_linkedin_writer_agent.py`, but you talk to it from
the terminal in a chat loop instead of a single hard-coded request.

What this adds on top of script 01:
  - A REPL: type a message, hit Enter, see the agent's reply.
  - In-session memory via a checkpointer + thread_id, so the agent
    remembers the CURRENT conversation (e.g. "make it shorter").
  - Slash commands you can type any time:
        /profile   show what the agent remembers about you
        /drafts    list saved drafts
        /show <n>  print the contents of draft #n from /drafts
        /reset     wipe profile.md back to "(unknown)" defaults
        /help      show this help
        /quit      exit (or just press Ctrl+C)

It uses the SAME `_data/` folder as script 01, so skills, memory, and
drafts carry over between the two scripts.

Run:
    uv run python examples/linkedin_writer/02_linkedin_writer_cli.py
"""

from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver

from deepagents import create_deep_agent
from deepagents.backends.filesystem import FilesystemBackend

load_dotenv()


ROOT = Path(__file__).parent / "_data"
DRAFTS_DIR = ROOT / "drafts"
PROFILE_FILE = ROOT / "memories" / "profile.md"
DRAFTS_DIR.mkdir(parents=True, exist_ok=True)


DEFAULT_PROFILE = (
    "## Profile\n"
    "- Name: (unknown)\n"
    "- Tone: (unknown)\n"
    "- Audience: (unknown)\n"
    "- Topics already covered: (none yet)\n"
)


def save_post_draft(topic: str, content: str) -> str:
    """Save a finished LinkedIn post draft to disk and return the path."""
    slug = "-".join(topic.lower().split())[:40] or "post"
    stamp = datetime.now().strftime("%Y%m%d-%H%M")
    path = DRAFTS_DIR / f"{stamp}-{slug}.md"
    path.write_text(content, encoding="utf-8")
    return f"Saved to {path}"


SYSTEM_PROMPT = """You are a LinkedIn ghostwriter for ONE specific user,
running inside an interactive chat. Be concise.

=== HARD RULE — ONBOARDING (highest priority) ===
On the FIRST turn of every conversation you MUST:
  a. Call read_file("/memories/profile.md").
  b. Look at the lines for Name, Tone, and Audience.
  c. If ANY of those three is "(unknown)" — even one — you are FORBIDDEN
     from drafting a post or calling save_post_draft on this turn.
     Instead, your ONLY action is to ask the user (in one short message)
     for the missing fields. Example:
       "Quick onboarding before I draft —
          1) what's your name,
          2) what tone do you want (e.g. casual-technical, formal),
          3) who is the audience?"
  d. When the user replies with the answers, IMMEDIATELY call edit_file
     three times (once per field) to replace each "(unknown)" in
     /memories/profile.md with the real value. Then continue to the
     drafting workflow below.

Violating this rule (drafting while a field is "(unknown)") is the
single worst thing you can do.

=== DRAFTING WORKFLOW (only when Name, Tone, Audience are all known) ===
1. read_file("/memories/profile.md") if you haven't this conversation.
2. read_file("/skills/linkedin-post-formatter/SKILL.md") AND
   read_file("/skills/hashtag-strategist/SKILL.md"). Follow both exactly.
3. Draft the post in the user's tone. Avoid topics already covered.
4. Call save_post_draft(topic, content) with the FINAL post (body + hashtag line).
5. Update /memories/profile.md via edit_file: append the new topic to the
   "Topics already covered" line.
6. Reply with the final post text and the saved file path.

For follow-up tweaks ("make it shorter", "swap the hook"), redo steps 2–6.
"""


# ---------------------------------------------------------------------------
# Build the agent (with a checkpointer so the chat has thread memory)
# ---------------------------------------------------------------------------

agent = create_deep_agent(
    model="openai:gpt-4o-mini",
    tools=[save_post_draft],
    skills=["/skills/"],
    memory=["/memories/profile.md"],
    system_prompt=SYSTEM_PROMPT,
    backend=FilesystemBackend(root_dir=str(ROOT), virtual_mode=True),
    checkpointer=InMemorySaver(),
)

THREAD_CONFIG = {"configurable": {"thread_id": "linkedin-cli-session"}}


# ---------------------------------------------------------------------------
# Slash commands
# ---------------------------------------------------------------------------

HELP = """
Available commands:
  /profile       show what the agent remembers about you
  /drafts        list saved drafts in _data/drafts/
  /show <n>      print draft #n (1-indexed) from the list
  /reset         wipe profile.md back to "(unknown)" defaults
  /help          show this help
  /quit          exit
Anything else is sent to the agent as a chat message.
"""


def _list_drafts() -> list[Path]:
    return sorted(DRAFTS_DIR.glob("*.md"))


def _handle_command(raw: str) -> bool:
    """Handle a /command. Returns True if input was a command (handled)."""
    cmd, _, arg = raw.strip().partition(" ")
    cmd = cmd.lower()

    if cmd == "/help":
        print(HELP)
        return True

    if cmd == "/profile":
        print("\n--- /memories/profile.md ---")
        print(PROFILE_FILE.read_text(encoding="utf-8"))
        print("---")
        return True

    if cmd == "/drafts":
        drafts = _list_drafts()
        if not drafts:
            print("(no drafts yet)")
        else:
            print(f"\n{len(drafts)} draft(s) in {DRAFTS_DIR}:")
            for i, p in enumerate(drafts, 1):
                print(f"  {i:>2}. {p.name}")
        return True

    if cmd == "/show":
        drafts = _list_drafts()
        try:
            idx = int(arg) - 1
            assert 0 <= idx < len(drafts)
        except (ValueError, AssertionError):
            print(f"Usage: /show <n>   (n between 1 and {len(drafts) or 0})")
            return True
        print(f"\n--- {drafts[idx].name} ---")
        print(drafts[idx].read_text(encoding="utf-8"))
        print("---")
        return True

    if cmd == "/reset":
        PROFILE_FILE.write_text(DEFAULT_PROFILE, encoding="utf-8")
        print("Profile reset.")
        return True

    if cmd in ("/quit", "/exit"):
        raise SystemExit(0)

    if cmd.startswith("/"):
        print(f"Unknown command: {cmd}. Type /help.")
        return True

    return False


# ---------------------------------------------------------------------------
# Pretty-print one agent turn
# ---------------------------------------------------------------------------

def _print_turn(result: dict) -> None:
    print("\n[ tool calls ]")
    saw_any = False
    for m in result["messages"]:
        if isinstance(m, AIMessage) and m.tool_calls:
            for tc in m.tool_calls:
                saw_any = True
                args_short = {
                    k: (str(v)[:80] + "...") if isinstance(v, str) and len(str(v)) > 80 else v
                    for k, v in tc["args"].items()
                }
                print(f"  -> {tc['name']}({args_short})")
        if isinstance(m, ToolMessage):
            text = m.content if isinstance(m.content, str) else str(m.content)
            print(f"  <- {m.name}: {text[:120]}")
    if not saw_any:
        print("  (none)")

    final = result["messages"][-1].content
    text = final[0]["text"] if isinstance(final, list) and final else final
    print("\nAGENT:")
    print(text)


# ---------------------------------------------------------------------------
# Main REPL
# ---------------------------------------------------------------------------

def main() -> None:
    print("=" * 60)
    print("  LinkedIn Writer — interactive CLI")
    print("=" * 60)
    print(f"Profile file:  {PROFILE_FILE}")
    print(f"Drafts folder: {DRAFTS_DIR}")
    print("Type /help for commands, /quit to exit.\n")

    while True:
        try:
            raw = input("YOU> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nbye.")
            return

        if not raw:
            continue

        if _handle_command(raw):
            continue

        try:
            result = agent.invoke(
                {"messages": [{"role": "user", "content": raw}]},
                config=THREAD_CONFIG,
            )
        except Exception as e:
            print(f"\n[error] {type(e).__name__}: {e}\n")
            continue

        _print_turn(result)
        print()


if __name__ == "__main__":
    main()
