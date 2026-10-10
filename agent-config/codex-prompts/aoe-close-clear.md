---
description: Return to the aoe navigator, start a new conversation with /new, then stop the session
---
Run this shell command now with no other action or reply: s=$(aoe session current --json); p=$(echo "$s" | jq -r .profile); i=$(echo "$s" | jq -r .id); tmux run-shell -b "$HOME/.local/bin/aoe-close-clear $p $i $TMUX_PANE /new >>/tmp/aoe-close.log 2>&1"; tmux detach-client; echo closing
