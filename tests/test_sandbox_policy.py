#!/usr/bin/env python3

from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]


class SandboxPolicyTest(unittest.TestCase):
    def test_claude_profiles_enforce_sandbox(self) -> None:
        settings_files = [
            ROOT / "claude" / ".claude-work" / "settings.json",
            ROOT / "claude" / ".claude-personal" / "settings.json",
        ]

        for settings_file in settings_files:
            with self.subTest(settings_file=settings_file):
                sandbox = json.loads(settings_file.read_text())["sandbox"]
                self.assertIs(sandbox["enabled"], True)
                self.assertIs(sandbox["failIfUnavailable"], True)
                self.assertIs(sandbox["allowUnsandboxedCommands"], False)

    def test_agent_policy_prohibits_unsandboxed_test_retries(self) -> None:
        policy = (ROOT / "agent-config" / "AGENTS.md").read_text()

        self.assertIn("Never disable or bypass the sandbox", policy)
        self.assertIn("never rerun a blocked command unsandboxed", policy)


if __name__ == "__main__":
    unittest.main()
