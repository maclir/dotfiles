#!/bin/sh

set -eu

repo_root=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
test_root="${TMPDIR:-/tmp}/dotfiles-smoke.$$"
trap 'rm -rf "$test_root"' EXIT HUP INT TERM

assert_equal() {
  expected=$1
  actual=$2
  label=$3
  if [ "$expected" != "$actual" ]; then
    printf 'FAIL: %s: expected %s, got %s\n' "$label" "$expected" "$actual" >&2
    exit 1
  fi
}

mkdir -p "$test_root/home" "$test_root/bin"

(
  HOME="$test_root/home"
  export HOME
  unset GH_CONFIG_DIR GH_HOST
  . "$repo_root/direnv/code/work/.envrc"
  assert_equal "$HOME/.config/gh-work" "$GH_CONFIG_DIR" "work GH_CONFIG_DIR"
  assert_equal "ghe.spotify.net" "$GH_HOST" "work GH_HOST"
)

(
  HOME="$test_root/home"
  export HOME
  unset GH_CONFIG_DIR GH_HOST AGENT_OF_EMPIRES_PROFILE
  . "$repo_root/direnv/spotify/.envrc"
  assert_equal "$HOME/.config/gh-work" "$GH_CONFIG_DIR" "spotify GH_CONFIG_DIR"
  assert_equal "work" "$AGENT_OF_EMPIRES_PROFILE" "spotify aoe profile"
)

(
  HOME="$test_root/home"
  export HOME
  unset GH_CONFIG_DIR GH_HOST
  . "$repo_root/direnv/code/personal/.envrc"
  assert_equal "$HOME/.config/gh-personal" "$GH_CONFIG_DIR" "personal GH_CONFIG_DIR"
  assert_equal "github.com" "$GH_HOST" "personal GH_HOST"
)

cat > "$test_root/bin/direnv" <<'EOF'
#!/bin/sh
if [ "${1:-}" = "export" ] && [ "${2:-}" = "bash" ]; then
  printf '%s\n' 'export GH_CONFIG_DIR=/tmp/from-direnv' 'export GH_HOST=example.test'
  exit 0
fi
exit 1
EOF
chmod +x "$test_root/bin/direnv"

(
  PATH="$test_root/bin:$PATH"
  export PATH
  unset GH_CONFIG_DIR GH_HOST
  . "$repo_root/agent-deck/.agent-deck/env/direnv-load.sh"
  assert_equal "/tmp/from-direnv" "$GH_CONFIG_DIR" "agent-deck GH_CONFIG_DIR"
  assert_equal "example.test" "$GH_HOST" "agent-deck GH_HOST"
)

agent_home="$test_root/agent-home"
HOME="$agent_home" make -s -C "$repo_root" agent-skills
for root in .claude .claude-work .claude-personal .codex .codex-work .codex-personal; do
  assert_equal "$repo_root/agent-config/AGENTS.md" "$(readlink "$agent_home/$root/AGENTS.md")" "$root policy"
  assert_equal "$repo_root/agent-skills/maintain-agent-instructions" "$(readlink "$agent_home/$root/skills/maintain-agent-instructions")" "$root skill"
done
for root in .claude .claude-work .claude-personal; do
  assert_equal "$repo_root/agent-config/CLAUDE.md" "$(readlink "$agent_home/$root/CLAUDE.md")" "$root Claude import"
  assert_equal "$repo_root/agent-config/block-git-push.py" "$(readlink "$agent_home/$root/hooks/block-git-push.py")" "$root Claude push hook"
done
for root in .codex .codex-work .codex-personal; do
  assert_equal "$repo_root/agent-config/no-push.rules" "$(readlink "$agent_home/$root/rules/no-push.rules")" "$root Codex push rule"
done
for root in .gemini .gemini-work/.gemini .gemini-personal/.gemini; do
  assert_equal "$repo_root/agent-config/AGENTS.md" "$(readlink "$agent_home/$root/GEMINI.md")" "$root Gemini policy"
  assert_equal "$repo_root/agent-skills/maintain-agent-instructions" "$(readlink "$agent_home/$root/skills/maintain-agent-instructions")" "$root skill"
done

printf 'All smoke tests passed.\n'
