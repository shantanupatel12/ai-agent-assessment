"""Task 5: break things on purpose. Uses a scripted fake model, so no API calls."""
import json
import re
import time

from agent import execute, run
from guards import call_with_timeout, with_retry
from tools import ROOT


def looping_model(history: list, json_mode: bool = False) -> str:
    return json.dumps({"thought": "again", "action": "calculator",
                       "args": {"expression": "1+1"}})


def slow_tool() -> str:
    time.sleep(3)
    return "done"


attempts = {"n": 0}


@with_retry(retries=3, base=0.2)
def flaky_model() -> str:
    attempts["n"] += 1
    if attempts["n"] < 3:
        raise ConnectionError("simulated outage")
    return "model answered"


def scan_for_keys() -> None:
    pattern = re.compile(r"AIza[\w-]{20,}|AQ\.[\w-]{20,}|gsk_\w{20,}|sk-[\w-]{20,}")
    hits = [p.name for p in ROOT.iterdir()
            if p.is_file() and pattern.search(p.read_text(encoding="utf-8", errors="ignore"))]
    print("Key scan of project files:", f"KEYS FOUND in {hits}" if hits else "no keys found")


if __name__ == "__main__":
    print("\n=== 1. STEP LIMIT (fake model) ===")
    run("loop forever", max_steps=3, model=looping_model)
    print("\n=== 2. TIMEOUT ===")
    print(call_with_timeout(slow_tool, {}, seconds=1))
    print("\n=== 3. RETRY (simulated failure) ===")
    print(flaky_model())
    print("\n=== 4. SCHEMA CHECK ===")
    print(execute("read_file", {}))
    print("\n=== 5. CONFIRMATION (type n to show a denial) ===")
    print(execute("write_file", {"path": "danger.txt", "content": "test"}))
    print("\n=== 6. SECRET HYGIENE ===")
    scan_for_keys()
