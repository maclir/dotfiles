#!/usr/bin/env python3

from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]


class SandboxPolicyTest(unittest.TestCase):
    def test_agent_policy_scopes_sandbox_retry_exceptions(self) -> None:
        policy = (ROOT / "agent-config" / "AGENTS.md").read_text()

        self.assertIn("Run Codex sessions with full access", policy)
        self.assertIn(
            "blocks `make test` or a read-only command that retrieves service logs",
            policy,
        )
        self.assertIn("If the sandbox blocks any other command", policy)
        self.assertIn("do not expand permissions solely to work around it", policy)


if __name__ == "__main__":
    unittest.main()
