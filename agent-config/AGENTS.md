# Communication

- Be concise and lead with the result.
- Write literally. Do not use idioms, metaphors, or figures of speech.
- Introduce a list by naming what it contains, not by teasing or warning about it. Write "Two constraints:", not "Two things that will bite if you don't know them".

# Workflow

- Finish every implementation iteration with the full project test suite: `make test`. Do not substitute partial tests. Run it as the entire shell command, with no `cd`, `&&`, pipe, or redirect, so a sandbox exclusion for `make test` matches it.
- Run tests inside the configured sandbox. Never disable or bypass the sandbox, and never rerun a blocked command unsandboxed.
- If the sandbox blocks a test, report the exact denied operation as a blocker. Do not request expanded permissions solely to make the test pass.
- If `make test` fails or cannot run, diagnose or report the blocker. Do not commit.
- After `make test` passes, commit unless the user explicitly asks not to. Only commit on the repository's existing `main` or `master` branch.
- Commit only changes from the current iteration. Preserve unrelated or pre-existing worktree changes.
- Do not push.

# Agent instructions

- Use the `maintain-agent-instructions` skill when creating or changing agent instructions.

# Google Cloud authentication

- Treat `CLOUDSDK_CONFIG` and `GOOGLE_APPLICATION_CREDENTIALS` as the selected work or personal profile. Before a Google Cloud operation, inspect repository-specific setup such as the `Makefile`; explicit repository credentials override the ambient profile.
- For non-interactive authenticated `gcloud` resource operations, set `CLOUDSDK_AUTH_CREDENTIAL_FILE_OVERRIDE` to the resolved `GOOGLE_APPLICATION_CREDENTIALS` file so Cloud SDK uses ADC instead of its separate CLI token store. Do not apply this override to authentication-management commands.
- Never print access tokens. A Cloud SDK CLI refresh prompt does not establish that the user is unauthenticated; verify the intended ADC path directly before reporting an authentication problem.
