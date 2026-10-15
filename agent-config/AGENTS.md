# Communication

- Be concise and lead with the result.
- Write literally. Do not use idioms, metaphors, or figures of speech.
- Introduce a list by naming what it contains, not by teasing or warning about it. Write "Two constraints:", not "Two things that will bite if you don't know them".
- State findings and corrections directly. Do not narrate your own process, concede points to the user, grade your earlier answers, or announce a claim's standing. Write the corrected fact, not "I overstated it"; write the evidence, not "the gap is real".
- Do not use rhetorical emphasis or persuasion. Give evidence and conclusion. Express uncertainty by naming the specific unknown.
- End when the content ends. No sign-offs, no offers of further help, no invitations to reply. State remaining work as a fact, not as a question or an offer.

# Code comments

- Comment why a constraint exists. Let names, types, structure, and tests carry what the code does.
- Do not narrate debugging history, incidents, or intent, and do not address the reader.
- Prefer changing the code or adding a test over explaining the code in prose.
- Delete a comment once the code or a test makes it redundant.

# Workflow

- Finish every implementation iteration with the full project test suite: `make test`. Do not substitute partial tests. Run it as the entire shell command, with no `cd`, `&&`, pipe, or redirect, so a sandbox exclusion for `make test` matches it.
- Run Codex sessions with full access.
- If a sandboxed session blocks `make test` or a read-only command that retrieves service logs, rerun that command outside the sandbox and report the denied operation alongside the result.
- If the sandbox blocks any other command, report the exact denied operation as a blocker and do not expand permissions solely to work around it.
- If `make test` fails or cannot run, diagnose or report the blocker. Do not commit.
- After `make test` passes, commit unless the user explicitly asks not to. In a linked Git worktree, commit on its checked-out branch even when it is not `main` or `master`; outside a linked worktree, only commit on the repository's existing `main` or `master` branch.
- Commit only changes from the current iteration. Preserve unrelated or pre-existing worktree changes.
- Do not push.

# Agent instructions

- Use the `maintain-agent-instructions` skill when creating or changing agent instructions.

# Clipboard

- When the user asks to copy text to the clipboard, write the exact text to the macOS clipboard, print that same text in the terminal so it is visible, and verify the clipboard contents with `pbpaste`.

# Google Cloud authentication

- Treat `CLOUDSDK_CONFIG` and `GOOGLE_APPLICATION_CREDENTIALS` as the selected work or personal profile. Before a Google Cloud operation, inspect repository-specific setup such as the `Makefile`; explicit repository credentials override the ambient profile.
- For non-interactive authenticated `gcloud` resource operations, set `CLOUDSDK_AUTH_CREDENTIAL_FILE_OVERRIDE` to the resolved `GOOGLE_APPLICATION_CREDENTIALS` file so Cloud SDK uses ADC instead of its separate CLI token store. Do not apply this override to authentication-management commands.
- Never print access tokens. A Cloud SDK CLI refresh prompt does not establish that the user is unauthenticated; verify the intended ADC path directly before reporting an authentication problem.

# Slack

- When drafting or sending a message in a one-person DM or a small group DM, post it at the top level, not as a thread reply.
