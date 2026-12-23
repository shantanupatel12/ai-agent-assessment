"""Safety brakes: retry, timeout, argument check, confirmation."""
import functools
import threading
import time

MAX_STEPS = 8
TOOL_TIMEOUT = 5.0


def with_retry(retries: int = 3, base: float = 4.0):
    """Try again up to `retries` times, waiting twice as long each time."""
    def deco(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            for i in range(retries + 1):
                try:
                    return fn(*args, **kwargs)
                except Exception as exc:
                    if i == retries:
                        raise
                    wait = base * 2 ** i
                    print(f"[retry {i + 1}/{retries}] {type(exc).__name__}; waiting {wait}s")
                    time.sleep(wait)
        return wrapper
    return deco


def call_with_timeout(fn, kwargs: dict, seconds: float = TOOL_TIMEOUT) -> str:
    """Run a tool in a background thread and stop waiting after `seconds`."""
    box: dict = {}

    def work() -> None:
        try:
            box["result"] = str(fn(**kwargs))
        except Exception as exc:
            box["result"] = f"Tool error: {type(exc).__name__}: {exc}"

    thread = threading.Thread(target=work, daemon=True)
    thread.start()
    thread.join(seconds)
    if thread.is_alive():
        print(f"[timeout] tool exceeded {seconds}s")
        return f"timeout after {seconds}s"
    return box.get("result", "Tool error: no result")


def check_args(required: list[str], args: object) -> str | None:
    """Return an error message if the arguments are wrong, else None."""
    if not isinstance(args, dict):
        return "Rejected: args must be an object"
    missing = [a for a in required if a not in args]
    extra = [a for a in args if a not in required]
    if missing or extra:
        return f"Rejected: missing args {missing}, unknown args {extra}"
    return None


def confirm(action: str, args: dict) -> bool:
    """Ask the human before anything is written."""
    print(f"[confirm] Agent wants to run {action} with {args}")
    print("Type y to allow, anything else to deny:")
    try:
        return input().strip().lower() == "y"
    except EOFError:
        return False
