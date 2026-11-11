---
name: aoe-spinoff
description: Spin the current topic off into a new dedicated aoe session (same profile) in this directory, another existing directory, or a new one, carrying over the context. Use when the user asks to move, spin off, or continue this work in its own session.
---

# Spin off into a new aoe session

1. Resolve the current session: `aoe session current --json` (fields `id`, `profile`, `path`). If it fails, use `$AOE_PROFILE` (default `work`), `$AOE_INSTANCE_ID`, and `$PWD`.
2. Ask with AskUserQuestion, in one call:
   - Directory: "This directory (<path>)", "Existing directory", "New directory". For the last two, take the path from the "Other"/notes answer, or ask once more. Expand `~`; resolve a bare name for a new directory under the parent of the current path.
   - Title: suggest 2–3 short kebab-case names from the topic.
   - Context (only when the directory is the current one): "Fork conversation" (full history via `--fork-from`) or "Handoff brief". A different directory always uses a handoff brief, because Claude resumes conversations per directory.
3. Validate: an existing directory must exist; a new directory must not exist yet — create it with `mkdir -p`. Refuse a title already live in `aoe -p <profile> list --json`.
4. For a handoff brief, write `<scratchpad>/handoff-<title>.md`: goal, decisions made, relevant files with absolute paths, open questions, and the next step. Write it as instructions to the new agent; make it self-contained.
5. Create and launch, matching this session's permission mode (`-y` when running with `--dangerously-skip-permissions`):
   - Fork: `aoe add -p <profile> -t <title> -y -l --fork-from <id> <path>`
   - Brief: `aoe add -p <profile> -t <title> -y -l <path>`, then `aoe send -p <profile> <title> "$(cat <brief file>)"`.
6. Confirm with `aoe -p <profile> session show <title>` and `aoe -p <profile> session capture <title>` that the agent is running and received the brief. Report the title, path, and profile. Do not close the current session.
