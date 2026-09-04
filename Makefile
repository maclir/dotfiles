.DEFAULT_GOAL := install

# Each top-level dir is a stow package except directories installed by
# dedicated targets below.
PACKAGES := $(filter-out direnv/ bin/ agent-config/ agent-skills/,$(sort $(dir $(wildcard */))))
DIRENV_FILES := $(shell find direnv -name '.envrc' 2>/dev/null)
AGENT_POLICY := $(CURDIR)/agent-config/AGENTS.md
AGENT_HOOK := $(CURDIR)/agent-config/block-git-push.py
AGENT_RULES := $(CURDIR)/agent-config/no-push.rules
AGENT_SKILL := $(CURDIR)/agent-skills/maintain-agent-instructions
AGENT_POLICY_ROOTS := $(HOME)/.claude-work $(HOME)/.claude-personal $(HOME)/.codex-work $(HOME)/.codex-personal
CLAUDE_PROFILE_ROOTS := $(HOME)/.claude-work $(HOME)/.claude-personal
CODEX_PROFILE_ROOTS := $(HOME)/.codex-work $(HOME)/.codex-personal
AGENT_SKILL_ROOTS := $(HOME)/.claude-work/skills $(HOME)/.claude-personal/skills $(HOME)/.codex-work/skills $(HOME)/.codex-personal/skills

.PHONY: install uninstall update pull bootstrap direnv agent-skills brew dump-brew test

install: agent-skills
	stow -t ~ $(PACKAGES)

uninstall:
	stow -Dt ~ $(PACKAGES)

update: pull install

pull:
	git pull

bootstrap:
	./bin/bootstrap.sh

# Symlink direnv .envrc files into their real locations under ~/code/...
# (stow can't help — these targets live outside $HOME).
direnv:
	@for f in $(DIRENV_FILES); do \
	  target=$$HOME/$${f#direnv/}; \
	  mkdir -p $$(dirname $$target); \
	  ln -snf $(CURDIR)/$$f $$target; \
	  echo "linked $$target — run: direnv allow $$(dirname $$target)"; \
	done

agent-skills:
	@for root in $(AGENT_POLICY_ROOTS); do \
	  mkdir -p $$root; \
	  chmod go-rwx $$root; \
	  ln -snf $(AGENT_POLICY) $$root/AGENTS.md; \
	done
	@for root in $(CLAUDE_PROFILE_ROOTS); do \
	  mkdir -p $$root/hooks; \
	  chmod go-rwx $$root/hooks; \
	  ln -snf $(AGENT_HOOK) $$root/hooks/block-git-push.py; \
	done
	@for root in $(CODEX_PROFILE_ROOTS); do \
	  mkdir -p $$root/rules; \
	  chmod go-rwx $$root/rules; \
	  ln -snf $(AGENT_RULES) $$root/rules/no-push.rules; \
	done
	@for root in $(AGENT_SKILL_ROOTS); do \
	  mkdir -p $$root; \
	  chmod go-rwx $$root; \
	  ln -snf $(AGENT_SKILL) $$root/maintain-agent-instructions; \
	done

brew:
	brew bundle --file ./Brewfile

dump-brew:
	brew bundle dump --force --describe --file ./Brewfile

test:
	./tests/smoke.sh
	PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests/test_block_git_push.py
	python3 agent-skills/maintain-agent-instructions/scripts/validate_agent_instructions.py --strict agent-skills/maintain-agent-instructions
