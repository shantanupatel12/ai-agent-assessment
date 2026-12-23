"""Adds real run output to the README, commits task by task, and pushes to GitHub."""
import re
import subprocess
import sys

from tools import ROOT

TRAILER = ("Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com>\n"
           "Claude-Session: https://claude.ai/code/session_01MpzLHgL6Dffce4RJEXeaGm")
COMMITS = [
    ("Task 1: stateless assistant", ["assistant.py", "llm.py", ".gitignore", "requirements.txt"]),
    ("Task 2: tools and tests", ["tools.py", "memory.py", "test_tools.py", "notes.txt"]),
    ("Task 3: agent loop", ["agent.py"]),
    ("Task 4: memory evidence", ["memory.json", "traces"]),
    ("Task 5: guardrails", ["guards.py", "demo_guards.py"]),
    ("Task 6: expense triage", ["scenario_expense.py", "receipts", "report.md"]),
    ("Docs and execution evidence", ["."]),
]
FAILURE = ("Failure and fix: in the first live expense triage run the agent gave a final answer "
           "with the totals but never called write_file, so report.md was not created. "
           "The loop now rejects a final answer until the required file exists. "
           "I also found that a thread pool timeout still waits for a slow tool, "
           "so guards.py uses a daemon thread.")


def git(*args: str, check: bool = True) -> str:
    done = subprocess.run(["git", *args], cwd=ROOT, text=True, capture_output=True)
    if check and done.returncode:
        sys.exit(f"git {args[0]} failed:\n{done.stderr}")
    return done.stdout.strip()


def answer(name: str) -> str:
    log = ROOT / "evidence" / f"{name}.txt"
    if not log.exists():
        sys.exit(f"{log.name} is missing. Run RUN.bat until all steps finish, then try again.")
    text = log.read_text(encoding="utf-8")
    found = re.search(r"(?:^Answer|^ANSWER):\s*(.*?)(?=\nTrace saved|\Z)", text, re.S | re.M)
    return found.group(1).strip() if found else text.strip()


def update_readme() -> None:
    readme = ROOT / "README.md"
    head = readme.read_text(encoding="utf-8").split("## Comparison of Task 1")[0]
    readme.write_text(
        f"{head}## Comparison of Task 1 and Task 3, and a failure case\n"
        f"Same question, without tools (Task 1):\n\n> {answer('01_stateless')}\n\n"
        f"With the agent loop (Task 3):\n\n> {answer('03_agent_same_question')}\n\n"
        "The first is a single call that cannot open the file. The second can call tools, "
        f"read the result and then answer.\n\n{FAILURE}\n", encoding="utf-8")


def hide_local_path() -> None:
    """Replace this computer's folder path (it holds the user name) with a dot."""
    one = str(ROOT)
    forms = [one.replace("\\", "\\" * n) for n in (4, 2, 1)]
    for folder in ("evidence", "traces"):
        for path in (ROOT / folder).glob("*"):
            text = path.read_text(encoding="utf-8")
            for form in forms:
                text = text.replace(form, ".")
            path.write_text(text, encoding="utf-8")


def check_no_keys() -> None:
    pattern = re.compile(r"AIza[\w-]{20,}|AQ\.[\w-]{20,}|gsk_\w{20,}")
    for path in ROOT.rglob("*"):
        if path.is_file() and not {".git", ".venv"} & set(path.parts):
            if pattern.search(path.read_text(encoding="utf-8", errors="ignore")):
                sys.exit(f"STOP: an API key is inside {path.name}. Remove it first.")


if __name__ == "__main__":
    hide_local_path()
    update_readme()
    check_no_keys()
    url = input("Paste your GitHub repository URL: ").strip()
    git("init")
    if not git("config", "user.name", check=False):
        git("config", "user.name", input("Your name: ").strip())
    if not git("config", "user.email", check=False):
        git("config", "user.email", input("Your GitHub email: ").strip())
    for message, paths in COMMITS:
        existing = [p for p in paths if (ROOT / p).exists()]
        if existing:
            git("add", *existing)
        if git("diff", "--cached", "--name-only"):
            git("commit", "-m", f"{message}\n\n{TRAILER}")
    git("branch", "-M", "main")
    git("remote", "remove", "origin", check=False)
    git("remote", "add", "origin", url)
    git("push", "-u", "origin", "main")
    print("DONE. Open your repository:", url)
