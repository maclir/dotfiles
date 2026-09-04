#!/usr/bin/env python3
"""Deny Claude Bash calls that invoke `git push`."""

from __future__ import annotations

import json
import re
import sys


GIT_PUSH = re.compile(
    r"(?:^|[;&|()\n]\s*)"
    r"(?:command\s+|env(?:\s+[A-Za-z_][A-Za-z0-9_]*=[^\s]+)*\s+|sudo\s+)?"
    r"(?:[^\s;&|()]+/)?git\s+"
    r"(?:(?:-C|-c|--git-dir|--work-tree|--namespace|--exec-path|--super-prefix|--config-env)\s+[^\s;&|()]+\s+|-[^\s;&|()]+\s+)*"
    r"push(?:\s|$|[;&|()])"
)


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, OSError):
        return 0

    command = payload.get("tool_input", {}).get("command", "")
    if payload.get("tool_name") != "Bash" or not isinstance(command, str):
        return 0
    if not GIT_PUSH.search(command):
        return 0

    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": "Pushing is disabled. Commit locally and stop.",
                }
            }
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
