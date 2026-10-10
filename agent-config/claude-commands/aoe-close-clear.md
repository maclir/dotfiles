---
description: Return to the aoe navigator, run /clear, then stop the session
allowed-tools: Bash(aoe:*), Bash(tmux:*), Bash(jq:*)
---
!`s=$(aoe session current --json); p=$(echo "$s" | jq -r .profile); i=$(echo "$s" | jq -r .id); tmux run-shell -b "$HOME/.local/bin/aoe-close-clear $p $i $TMUX_PANE /clear >>/tmp/aoe-close.log 2>&1"; tmux detach-client; echo closing`
