---
name: maintain-agent-instructions
description: Audit, create, or revise agent guidance and configuration, including AGENTS.md, CLAUDE.md, agent rules, commands, skills, memory, and MCP-facing instructions. Use whenever changing agent instructions or deciding what should be always loaded, scoped, or on demand. Do not use for ordinary application documentation.
---

# Maintain Agent Instructions

Keep the effective instruction set small, current, and unambiguous.

## Workflow

1. Check the current official [OpenAI Codex documentation](https://developers.openai.com/codex/guides/agents-md) for `AGENTS.md`, rules, and skills, plus the current [Anthropic Claude Code documentation](https://code.claude.com/docs/en/memory) for `CLAUDE.md`, rules, memory, and skills. Follow links from those entry points because feature URLs change. If live documentation is unavailable, use installed tool documentation and state that currency was not verified.
2. Inventory every effective instruction layer from the user profile through the current path:
   - Resolve `CODEX_HOME` and `CLAUDE_CONFIG_DIR`; do not assume the default home directories.
   - Follow each tool's documented loading order, imports, overrides, and path-scoped rules. Treat additive instructions as conflicts until reconciled.
   - Include enabled memory, agent definitions, hooks, permissions, plugins, and MCP configuration.
   - List filenames, configuration keys, and capability names without printing credential values or private memory content.
   - Distinguish always-loaded material from on-demand material.
3. Assign each item to one place:
   - User or project-root instructions: stable rules that apply to nearly every task in that scope.
   - Nested rules: stable constraints that apply only to matching paths.
   - Skills or agent/slash commands: occasional multi-step procedures.
   - Reference documentation: architecture, product knowledge, examples, and operational detail consulted only when relevant.
   - Memory: a small durable fact that is not better represented by source, tests, configuration, or documentation.
4. Remove duplication and conflicts. Use `AGENTS.md` as the canonical cross-agent project file. When Claude needs the same content, make `CLAUDE.md` contain only `@AGENTS.md`.
5. Write direct, imperative, verifiable bullets. Keep root guidance well below 200 lines and aim for fewer than 80. Include only information whose absence is likely to cause a real mistake.
6. Run `scripts/validate_agent_instructions.py` against the changed scope. This checks instruction hygiene only; afterward run the repository's authoritative validation command, normally `make test`.

## Keep

- The authoritative build and full-test command.
- Stable, non-obvious invariants that code or tests cannot express clearly.
- Repository-specific safety boundaries and external-action requirements.
- A short pointer to the source of truth when an agent cannot discover it reliably.

## Exclude

- Task history, current implementation state, dated rollout notes, and completed work.
- File inventories, broad architecture summaries, tutorials, and facts easily discovered from source.
- Volatile IDs, URLs, thresholds, team rosters, personal data, credentials, or secret values.
- Generic advice the model already knows, repeated rules, and long rationales.
- Automatic reads of large documents “just in case.”
- Instructions to skip, weaken, or replace the repository's authoritative test suite.

## Configuration boundaries

- Put deterministic enforcement in configuration or hooks, not prose alone.
- Keep secrets and identity-specific MCP configuration outside public repositories; reference environment variables instead.
- Scope MCP servers and write permissions to the narrowest profile that uses them.
- Prefer a deterministic prerequisite check with an actionable failure over an instruction that asks the model to infer local state.

Treat validator warnings as review prompts, not as permission to rewrite unrelated files.
