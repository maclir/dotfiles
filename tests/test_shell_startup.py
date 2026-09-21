#!/usr/bin/env python3

from __future__ import annotations

import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]
PROFILE = ROOT / "shell" / ".profile"
ZSHRC = ROOT / "shell" / ".zshrc"


class ShellStartupTest(unittest.TestCase):
    def test_git_completion_does_not_shadow_zsh_helper(self) -> None:
        completion = ROOT / "shell" / ".oh-my-zsh" / "completions" / "_git_checkout"

        self.assertFalse(completion.exists())

    def test_zsh_configuration_is_valid(self) -> None:
        result = subprocess.run(
            ["zsh", "-n", str(ROOT / "shell" / ".zprofile"), str(ZSHRC)],
            capture_output=True,
            text=True,
        )

        self.assertEqual(result.returncode, 0, result.stderr)

    def test_profile_does_not_initialize_interactive_tools(self) -> None:
        profile = PROFILE.read_text()

        self.assertNotIn("nvm.sh", profile)
        self.assertNotIn("bash_completion", profile)
        self.assertNotIn("java_home", profile)
        self.assertIn("openjdk@21", profile)
        self.assertIn('export NVM_SYMLINK_CURRENT=true', profile)
        self.assertIn('export PATH="$NVM_DIR/current/bin:$PATH"', profile)

    def test_zshrc_defers_nvm_and_bypasses_tune_node_setup(self) -> None:
        zshrc = ZSHRC.read_text()

        self.assertIn('source "$nvm_script" --no-use', zshrc)
        self.assertIn('source "$_tune_credentials" interactive', zshrc)
        self.assertGreaterEqual(zshrc.count("typeset -U path fpath"), 2)
        self.assertNotIn("tune.sh' interactive", zshrc)
        self.assertNotIn("tune.sh' interactive_tail", zshrc)
        self.assertNotIn("export HENDRIX_API_KEY=", zshrc)


if __name__ == "__main__":
    unittest.main()
