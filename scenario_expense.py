"""Task 6, scenario A: expense triage. The agent writes report.md."""
from agent import run
from tools import ROOT

GOAL = (
    "List the files in the receipts folder and read every receipt. "
    "Use the calculator to total spend per category. Flag every receipt with an "
    "amount over 500. Write report.md with a table of category totals and a list "
    "of flagged receipt file names, then give a short final answer."
)


def expected() -> tuple[dict[str, int], list[str]]:
    """Plain-code answer key, used only to check the agent's report."""
    totals: dict[str, int] = {}
    flagged: list[str] = []
    for path in sorted((ROOT / "receipts").glob("*.txt")):
        fields = dict(line.split(": ", 1)
                      for line in path.read_text(encoding="utf-8").splitlines())
        amount = int(fields["Amount"])
        totals[fields["Category"]] = totals.get(fields["Category"], 0) + amount
        if amount > 500:
            flagged.append(path.name)
    return totals, flagged


def check() -> bool:
    report = ROOT / "report.md"
    if not report.exists():
        print("CHECK FAILED: report.md was not created")
        return False
    text = report.read_text(encoding="utf-8").replace(",", "")
    totals, flagged = expected()
    wanted = [str(v) for v in totals.values()] + flagged
    missing = [w for w in wanted if w not in text]
    print("Expected totals:", totals, "| flagged:", flagged)
    print("CHECK PASSED" if not missing else f"CHECK FAILED, missing: {missing}")
    return not missing


if __name__ == "__main__":
    (ROOT / "report.md").unlink(missing_ok=True)
    run(GOAL, max_steps=15, required_file="report.md")
    raise SystemExit(0 if check() else 1)
