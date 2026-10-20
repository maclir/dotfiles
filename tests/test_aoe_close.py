import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "aoe" / ".local" / "bin" / "aoe-close"

FAKE_AOE = """#!/bin/sh
case "$1 $2" in
  "session current") echo '{"profile": "work", "id": "bdba88e25c7e4578"}' ;;
  "list --all") echo '[{"id": "367b47dcdfb9472d", "profile": "personal"}, {"id": "bdba88e25c7e4578", "profile": "work"}]' ;;
  *) exit 1 ;;
esac
"""

CONVERSATION = "e7e70700-test-conversation"

FAKE_TMUX = """#!/bin/sh
echo "$*" >> "$CALLS"
case "$1" in
  list-sessions) printf 'aoe_other_367b47dc\\naoe_Georgians_bdba88e2\\n' ;;
  display-message) echo '%7' ;;
  list-panes) printf 'aoe_other_367b47dc\\t/work/other\\naoe_Georgians_bdba88e2\\t%s\\nmain\\t%s\\n' "$PANE_DIR" "$PANE_DIR" ;;
esac
"""


class AoeCloseTest(unittest.TestCase):
    def run_close(self, *args, tmux_pane=None, conversation=CONVERSATION, in_pane_dir=False, check=True):
        with tempfile.TemporaryDirectory() as tmp:
            bin_dir = Path(tmp)
            for name, body in (("aoe", FAKE_AOE), ("tmux", FAKE_TMUX)):
                path = bin_dir / name
                path.write_text(body)
                path.chmod(0o755)
            hooks = bin_dir / "hooks"
            for session_id, conv in (("367b47dcdfb9472d", "other"), ("bdba88e25c7e4578", CONVERSATION)):
                (hooks / session_id).mkdir(parents=True)
                (hooks / session_id / f"session_id.{conv}").write_text(conv)
            calls = bin_dir / "calls"
            calls.touch()
            pane_dir = (bin_dir / "zynk").resolve()
            pane_dir.mkdir()
            env = {k: v for k, v in os.environ.items() if k not in ("TMUX", "TMUX_PANE")}
            env.update(
                PATH=f"{bin_dir}:{env['PATH']}",
                CALLS=str(calls),
                AOE_HOOKS_DIR=str(hooks),
                CLAUDE_CODE_SESSION_ID=conversation,
                PANE_DIR=str(pane_dir),
            )
            if tmux_pane:
                env["TMUX_PANE"] = tmux_pane
            result = subprocess.run(
                [str(SCRIPT), *args], env=env, capture_output=True, text=True, check=check,
                cwd=pane_dir if in_pane_dir else tmp,
            )
            return result, calls.read_text().splitlines()

    def test_unknown_conversation_outside_aoe_dirs_fails_without_closing(self):
        result, calls = self.run_close(conversation="missing", check=False)
        self.assertNotEqual(0, result.returncode)
        self.assertIn("no single aoe session in", result.stdout)
        self.assertFalse(any(c.startswith(("run-shell", "detach-client")) for c in calls))

    def test_background_job_conversation_matches_aoe_pane_by_directory(self):
        result, calls = self.run_close("/clear", conversation="background-job", in_pane_dir=True)
        self.assertEqual("closing\n", result.stdout)
        run_shell = next(c for c in calls if c.startswith("run-shell"))
        self.assertIn("'work' 'bdba88e25c7e4578' '%7' '/clear'", run_shell)

    def test_resolves_session_from_conversation_without_tmux_env(self):
        result, calls = self.run_close("/clear")
        self.assertEqual("closing\n", result.stdout)
        self.assertIn("display-message -p -t aoe_Georgians_bdba88e2: #{pane_id}", calls)
        run_shell = next(c for c in calls if c.startswith("run-shell"))
        self.assertIn("'work' 'bdba88e25c7e4578' '%7' '/clear'", run_shell)
        self.assertEqual("detach-client -s aoe_Georgians_bdba88e2", calls[-1])

    def test_prefers_tmux_pane_when_set(self):
        _, calls = self.run_close(tmux_pane="%3")
        self.assertFalse(any(c.startswith("display-message") for c in calls))
        run_shell = next(c for c in calls if c.startswith("run-shell"))
        self.assertIn("'%3' ''", run_shell)


if __name__ == "__main__":
    unittest.main()
