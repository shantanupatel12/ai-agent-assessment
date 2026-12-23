import time
import unittest

from agent import execute, run
from guards import call_with_timeout
from tools import calculator, read_file


class ToolTests(unittest.TestCase):
    def test_power(self):
        self.assertEqual(calculator("2**10"), "1024")

    def test_code_injection_rejected(self):
        with self.assertRaises(ValueError):
            calculator("__import__('os')")

    def test_huge_power_rejected(self):
        with self.assertRaises(ValueError):
            calculator("9**9**9")

    def test_outside_workspace_denied(self):
        with self.assertRaises(PermissionError):
            read_file("../secret.txt")

    def test_missing_args_rejected(self):
        self.assertIn("Rejected", execute("read_file", {}))

    def test_unknown_tool(self):
        self.assertIn("Unknown tool", execute("fly", {}))

    def test_write_needs_approval(self):
        result = execute("write_file", {"path": "x.txt", "content": "a"},
                         approve=lambda *_: False)
        self.assertIn("Denied", result)

    def test_timeout(self):
        self.assertIn("timeout", call_with_timeout(lambda: time.sleep(1), {}, 0.1))

    def test_loop_reads_then_finishes(self):
        replies = iter([
            '{"action": "read_file", "args": {"path": "notes.txt"}}',
            '{"action": "calculator", "args": {"expression": "12+30+8"}}',
            '{"action": "final", "answer": "50"}',
        ])
        result = run("sum", model=lambda *a, **k: next(replies))
        self.assertEqual(result["answer"], "50")
        self.assertEqual(result["trace"][1]["observation"], "50")


if __name__ == "__main__":
    unittest.main()
