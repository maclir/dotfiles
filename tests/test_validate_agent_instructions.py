#!/usr/bin/env python3

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path


VALIDATOR = (
    Path(__file__).parents[1]
    / "agent-skills"
    / "maintain-agent-instructions"
    / "scripts"
    / "validate_agent_instructions.py"
)


def validate(path: Path, *, strict: bool = False) -> subprocess.CompletedProcess[str]:
    command = ["python3", str(VALIDATOR)]
    if strict:
        command.append("--strict")
    command.append(str(path))
    return subprocess.run(command, capture_output=True, text=True)


class ValidateAgentInstructionsTest(unittest.TestCase):
    def test_counts_trailing_newline_correctly_and_skips_worktrees(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "AGENTS.md").write_text("# Rules\n" + "- rule\n" * 199)
            nested = root / ".worktrees" / "old"
            nested.mkdir(parents=True)
            (nested / "AGENTS.md").write_text("# Old\n" + "- stale\n" * 300)

            result = validate(root, strict=True)

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn("review threshold", result.stdout)

    def test_follows_imports_and_suppresses_prefixed_secret_value(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            fake_value = "notarealcredentialvalue"
            (root / "CLAUDE.md").write_text("@private-guide.md\n")
            (root / "private-guide.md").write_text(
                f'OPENAI_API_KEY="{fake_value}"\n'
            )

            result = validate(root)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("possible assigned secret; value suppressed", result.stdout)
            self.assertNotIn(fake_value, result.stdout)

    def test_scans_agent_settings(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            settings = root / ".claude" / "settings.json"
            settings.parent.mkdir()
            settings.write_text('{"SLACK_BOT_TOKEN": "abcdefghijklmnopqrstuv"}\n')

            result = validate(root)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("possible assigned secret; value suppressed", result.stdout)


if __name__ == "__main__":
    unittest.main()
