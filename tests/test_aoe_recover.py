import os
import signal
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "aoe" / ".local" / "bin" / "aoe-recover"

FAKE_TMUX = """#!/bin/sh
case "$1" in
  list-sessions) printf 'aoe_wedding_e027c93d\\n' ;;
  list-panes) printf '%s %s 1795993571\\n' "$FAKE_PANE_DEAD" "$FAKE_PANE_EXIT" ;;
esac
"""

FAKE_AOE = """#!/bin/sh
echo "aoe $*" >> "$CALLS"
case "$3 $4" in
  "session show")
    if [ -f "$RESTARTED_FLAG" ]; then
      echo '{"status": "idle"}'
    else
      printf '{"status": "%s"}\\n' "$FAKE_AOE_STATUS"
    fi
    ;;
  "session restart")
    touch "$RESTARTED_FLAG"
    echo "Restarted session"
    ;;
  *) exit 1 ;;
esac
"""

FAKE_PEYK = """#!/bin/sh
echo "peyk $*" >> "$CALLS"
"""

FAKE_DIAG = """#!/bin/sh
echo "diag-stub $(basename "$0") $*"
"""


class AoeRecoverTest(unittest.TestCase):
    def run_recover(
        self,
        *,
        old_status="Idle",
        pane_dead="1",
        pane_exit="143",
        aoe_status="error",
        cooldown_secs=600,
        state_dir=None,
        log_file=None,
        detach=False,
    ):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bin_dir = root / "bin"
            bin_dir.mkdir()
            for name, body in (
                ("tmux", FAKE_TMUX),
                ("aoe", FAKE_AOE),
                ("peyk", FAKE_PEYK),
                ("sysctl", FAKE_DIAG),
                ("memory_pressure", FAKE_DIAG),
                ("ps", FAKE_DIAG),
                ("log", FAKE_DIAG),
            ):
                p = bin_dir / name
                p.write_text(body)
                p.chmod(0o755)
            calls = root / "calls"
            calls.touch()
            restarted_flag = root / "restarted"
            sdir = Path(state_dir) if state_dir else root / "state"
            lfile = Path(log_file) if log_file else root / "recover.log"
            env = os.environ.copy()
            env.update(
                PATH=f"{bin_dir}:{env['PATH']}",
                CALLS=str(calls),
                RESTARTED_FLAG=str(restarted_flag),
                FAKE_PANE_DEAD=pane_dead,
                FAKE_PANE_EXIT=pane_exit,
                FAKE_AOE_STATUS=aoe_status,
                AOE_RECOVER_LOG=str(lfile),
                AOE_RECOVER_STATE_DIR=str(sdir),
                AOE_RECOVER_COOLDOWN_SECS=str(cooldown_secs),
                PEYK_BIN=str(bin_dir / "peyk"),
                AOE_SESSION_ID="e027c93d937647a4",
                AOE_PROFILE="personal",
                AOE_SESSION_TITLE="wedding",
                AOE_OLD_STATUS=old_status,
                AOE_NEW_STATUS="Error",
            )
            if detach:
                return self.run_detached_like_aoe(env, calls), lfile.read_text()
            result = subprocess.run(
                [str(SCRIPT), "--run"],
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            return result, calls.read_text().splitlines()

    def run_detached_like_aoe(self, env, calls):
        # aoe runs the hook as a process-group leader and SIGKILLs the group
        # as soon as the hook exits.
        hook = subprocess.Popen(
            [str(SCRIPT)],
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        self.assertEqual(0, hook.wait(timeout=10))
        try:
            os.killpg(hook.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            lines = calls.read_text().splitlines()
            if "peyk ping" in lines:
                return lines
            time.sleep(0.1)
        return calls.read_text().splitlines()

    def test_restarts_idle_session_killed_by_sigterm_and_logs_diag(self):
        result, calls = self.run_recover(old_status="Idle", pane_dead="1", pane_exit="143")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("aoe -p personal session restart e027c93d937647a4", calls)
        self.assertIn("peyk ping", calls)
        self.assertIn("--- sysctl swapusage ---", result.stdout)
        self.assertIn("--- end diag ---", result.stdout)
        self.assertNotIn("invalid option", result.stderr)

    def test_detached_worker_survives_aoe_killing_hook_process_group(self):
        calls, log = self.run_recover(detach=True)
        self.assertIn("aoe -p personal session restart e027c93d937647a4", calls, log)
        self.assertIn("peyk ping", calls, log)

    def test_restarts_idle_session_killed_by_sigkill(self):
        result, calls = self.run_recover(old_status="idle", pane_dead="1", pane_exit="137")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("aoe -p personal session restart e027c93d937647a4", calls)

    def test_skips_non_idle_session_but_still_logs_diag_and_pings_peyk(self):
        for status in ("Running", "Waiting", "Starting"):
            result, calls = self.run_recover(old_status=status, pane_dead="1", pane_exit="143")
            self.assertEqual(0, result.returncode)
            self.assertFalse(any("session restart" in c for c in calls), status)
            self.assertIn("peyk ping", calls)
            self.assertIn("--- sysctl swapusage ---", result.stdout)

    def test_skips_non_signal_exit_code_and_live_pane(self):
        for dead, code in (("1", "1"), ("0", "")):
            result, calls = self.run_recover(old_status="Idle", pane_dead=dead, pane_exit=code)
            self.assertEqual(0, result.returncode)
            self.assertFalse(any("session restart" in c for c in calls))
            self.assertIn("peyk ping", calls)
            self.assertNotIn("--- sysctl swapusage ---", result.stdout)

    def test_cooldown_prevents_second_restart_within_window(self):
        with tempfile.TemporaryDirectory() as shared:
            sdir = Path(shared) / "state"
            r1, calls1 = self.run_recover(state_dir=sdir, cooldown_secs=600)
            self.assertEqual(0, r1.returncode)
            self.assertIn("aoe -p personal session restart e027c93d937647a4", calls1)

            r2, calls2 = self.run_recover(state_dir=sdir, cooldown_secs=600)
            self.assertEqual(0, r2.returncode)
            self.assertFalse(any("session restart" in c for c in calls2))
            self.assertIn("cooldown active", r2.stdout)
            self.assertIn("peyk ping", calls2)

    def test_skips_when_session_no_longer_in_error(self):
        result, calls = self.run_recover(aoe_status="idle")
        self.assertEqual(0, result.returncode)
        self.assertFalse(any("session restart" in c for c in calls))
        self.assertIn("current status is idle, not error", result.stdout)


if __name__ == "__main__":
    unittest.main()
