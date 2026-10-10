---
description: Return to the aoe navigator and stop the current session (Ctrl-q, then x)
---
Run this shell command now with no other action or reply: s=$(aoe session current --json); p=$(echo "$s" | jq -r .profile); i=$(echo "$s" | jq -r .id); tmux run-shell -b "for n in \$(seq 60); do sleep 1; /opt/homebrew/bin/aoe session show -p $p $i --json | grep -q '\"status\": \"running\"' || break; done; $HOME/.local/bin/aoe-patched session stop -p $p $i >>/tmp/aoe-close.log 2>&1"; tmux detach-client; echo closing
