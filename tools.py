"""Task 2: the tools the agent may use."""
import ast
import operator
import pathlib
from typing import Any

from memory import recall, remember

ROOT = pathlib.Path(__file__).resolve().parent
_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Pow: operator.pow, ast.USub: operator.neg,
}


def _eval(node: ast.AST) -> float:
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        left, right = _eval(node.left), _eval(node.right)
        if isinstance(node.op, ast.Pow) and (abs(right) > 100 or abs(left) > 10**6):
            raise ValueError("power too large")
        return _OPS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.operand))
    raise ValueError("unsupported expression")


def calculator(expression: str) -> str:
    if len(expression) > 500:
        raise ValueError("expression too long")
    return str(_eval(ast.parse(expression, mode="eval").body))


def _safe_path(path: str) -> pathlib.Path:
    full = (ROOT / path).resolve()
    if not full.is_relative_to(ROOT):
        raise PermissionError("path outside workspace")
    return full


def read_file(path: str) -> str:
    return _safe_path(path).read_text(encoding="utf-8")[:4000]


def list_files(folder: str) -> str:
    base = _safe_path(folder)
    return ", ".join(sorted(p.relative_to(ROOT).as_posix() for p in base.iterdir()))


def word_count(text: str) -> str:
    return str(len(text.split()))


def write_file(path: str, content: str) -> str:
    full = _safe_path(path)
    if full.suffix not in {".md", ".csv", ".txt"}:
        raise PermissionError("only .md, .csv, .txt files may be written")
    full.write_text(content, encoding="utf-8")
    return f"wrote {path}"


def _tool(fn, args: list[str], desc: str, confirm: bool = False) -> dict[str, Any]:
    return {"fn": fn, "args": args, "desc": desc, "confirm": confirm}


TOOLS: dict[str, dict[str, Any]] = {
    "read_file": _tool(read_file, ["path"], "Read a text file inside the workspace."),
    "list_files": _tool(list_files, ["folder"], "List files in a workspace folder."),
    "word_count": _tool(word_count, ["text"], "Count whitespace-separated words."),
    "calculator": _tool(calculator, ["expression"], "Evaluate arithmetic safely."),
    "write_file": _tool(write_file, ["path", "content"], "Write a report file.", True),
    "remember": _tool(remember, ["key", "value"], "Save a durable fact.", True),
    "recall": _tool(recall, ["key"], "Look up a saved fact."),
}


def describe_tools() -> str:
    return "\n".join(
        f"- {name}({', '.join(t['args'])}): {t['desc']}" for name, t in TOOLS.items()
    )


if __name__ == "__main__":
    print(describe_tools())
