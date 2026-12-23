"""Runs every task in order and saves the output in evidence/."""
import os
import subprocess
import sys

from tools import ROOT

STEPS = [
    ("00_tests", ["-m", "unittest", "-v", "test_tools"]),
    ("01_stateless", ["assistant.py"]),
    ("02_tools", ["tools.py"]),
    ("03_agent_sum", ["agent.py"]),
    ("03_agent_same_question", ["agent.py", "How many words are in the file notes.txt?"]),
    ("03_step_limit", ["agent.py", "Read missing.txt and report its first line.", "1"]),
    ("04_memory_A", ["agent.py", "Remember that my project_deadline is 30 December 2026."]),
    ("04_memory_B", ["agent.py", "What is my project deadline? Use recall with key project_deadline."]),
    ("05_guards", ["demo_guards.py"]),
    ("06_scenario", ["scenario_expense.py"]),
]


def run_step(name: str, args: list[str]) -> bool:
    print(f"\n########## {name} ##########", flush=True)
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    with open(ROOT / "evidence" / f"{name}.txt", "w", encoding="utf-8") as log:
        proc = subprocess.Popen(
            [sys.executable, "-u", *args], cwd=ROOT, env=env, text=True,
            encoding="utf-8", stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        for line in proc.stdout:
            print(line, end="", flush=True)
            log.write(line)
        return proc.wait() == 0


if __name__ == "__main__":
    if not os.environ.get("GEMINI_API_KEY"):
        key = input("Paste your Gemini API key and press Enter: ").strip().strip("\"'")
        os.environ["GEMINI_API_KEY"] = key
        os.system("cls" if os.name == "nt" else "clear")
    (ROOT / "evidence").mkdir(exist_ok=True)
    print("When it asks for permission, type y (in 05_guards type n).")
    done_file = ROOT / "evidence" / "done.txt"
    done = done_file.read_text().split() if done_file.exists() else []
    for name, args in STEPS:
        if name in done:
            continue  # already passed, do not waste API calls
        if run_step(name, args):
            done_file.open("a").write(name + "\n")
        else:
            print(f"\nSTOPPED at {name}. Send a screenshot of the error.")
            break
    else:
        print("\nALL STEPS FINISHED. Send the evidence folder for checking.")
