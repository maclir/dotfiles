# Sourced by agent-deck into the tmux pane before an agent starts.
# Delegate to direnv so each project inherits its work or personal environment.
if command -v direnv >/dev/null 2>&1; then
  eval "$(direnv export bash 2>/dev/null)" || true
fi
