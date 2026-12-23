"""Long-term memory (memory.json) and run snapshots (traces/)."""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
STORE = ROOT / "memory.json"


def _load() -> dict:
    return json.loads(STORE.read_text(encoding="utf-8")) if STORE.exists() else {}


def remember(key: str, value: str) -> str:
    data = _load()
    data[key] = value
    STORE.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return f"stored {key}"


def recall(key: str) -> str:
    data = _load()
    if key in data:
        return str(data[key])
    return f"not found. Saved keys: {list(data)}"


def snapshot(run_id: str, data: dict) -> pathlib.Path:
    folder = ROOT / "traces"
    folder.mkdir(exist_ok=True)
    path = folder / f"run_{run_id}.json"
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return path
