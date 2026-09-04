#!/usr/bin/env python3

from __future__ import annotations

import json
import subprocess
import unittest
from pathlib import Path


HOOK = Path(__file__).parents[1] / "agent-config" / "block-git-push.py"


def run_hook(command: str) -> dict:
    result = subprocess.run(
        ["python3", str(HOOK)],
        input=json.dumps({"tool_name": "Bash", "tool_input": {"command": command}}),
        capture_output=True,
        check=True,
        text=True,
    )
    return json.loads(result.stdout) if result.stdout else {}


class BlockGitPushTest(unittest.TestCase):
    def test_blocks_push_variants(self) -> None:
        commands = [
            "git push",
            "git push origin main",
            "/usr/bin/git push --force-with-lease",
            "git -C repo push origin master",
            "make test && git push",
            "env CI=1 git push origin main",
        ]
        for command in commands:
            with self.subTest(command=command):
                output = run_hook(command)
                decision = output["hookSpecificOutput"]["permissionDecision"]
                self.assertEqual(decision, "deny")

    def test_allows_non_push_commands(self) -> None:
        commands = [
            "git status",
            "git commit -m 'mention git push in prose'",
            "printf 'git push'",
            "make test",
        ]
        for command in commands:
            with self.subTest(command=command):
                self.assertEqual(run_hook(command), {})


if __name__ == "__main__":
    unittest.main()
