---
name: commit
description: Make a commit in Git with an appropriate commit message for the currently staged changes.
allowed-tools: Bash(git *) Bash(python3 *cross-subagents/scripts/models.py normalize-id *)
---

Please make a commit with an appropriate commit message for the currently
staged changes.

Don't touch the staged changes, just create the commit.

The first line of the commit message should be a concise summary of the
changes (50 characters or less).  You shouldn't follow the conventional
commits, in other words, just write a normal commit message without any
special prefixes.

The second line of the commit message should be blank.

The rest of the commit message should provide more detailed explanations
about the changes, wrapped at 72 characters.

If you have some references like issues or pull requests, you can add
them in the body of the commit message, usually after a blank line.
Issues and pull requests should be referenced as full URLs instead of
\#numbers, and you can put some verbs like "Fixes" or "Closes" before
the URLs.  For just references without any verbs, you can just put the
URLs in the body.

When running `git commit`, pass the commit message via a HEREDOC to
preserve newlines correctly.  Never use literal `\n` escape sequences
inside a quoted string, as they will appear as literal characters in
the commit message.  For example:

~~~~ bash
git commit -m "$(cat <<'EOF'
Summary line here

Detailed explanation here.
EOF
)"
~~~~

You don't have to format the commit message in Markdown, just write plain text.
However, you can use some conventions that are commonly used in commit messages,
such as using bullet points, numbered lists, or separating paragraphs with blank
lines.

If the repository uses [Sacho](https://sacho.dev/) to manage its changelog,
include a `Changelog: none` trailer in the final trailer block when the
staged changes contain no changelog update.

Don't put `Generated with [Claude Code](https://claude.ai/code)`, or
`Co-authored-by` trailers at the end of the commit message. Add an
`Assisted-by` trailer for yourself and for each significant delegated
contribution that affected the commit. Use this format:

~~~~
Assisted-by: AGENT_NAME:MODEL_VERSION
~~~~

### Find the model ID before committing

Use the current turn's runtime metadata, the active model ID shown by the
client, or the user's explicit identification of the session model. When
the exact ID is missing, look it up using the current session's ID:

- **Codex:** Use `CODEX_THREAD_ID` (or `CODEX_SESSION_ID` when it identifies
  the thread). Find `rollout-*-<id>.jsonl` under
  `${CODEX_HOME:-$HOME/.codex}/sessions/` and verify the `session_meta`
  record's `payload.id`. Read `payload.model` from the current turn's
  `turn_context`.
- **Claude Code:** Use `CLAUDE_CODE_SESSION_ID` from the tool shell. Look for
  `projects/*/<id>.jsonl` under `${CLAUDE_CONFIG_DIR:-$HOME/.claude}`, or
  use the current session's `transcript_path` from hook or status-line
  metadata. Read `message.model` from the latest current-turn `assistant`
  record with the matching `sessionId`. For the main session, skip sidechain
  records and synthetic models such as `<synthetic>`. If status-line metadata
  is available, `model.id` gives the active model directly.
- **OpenCode:** Use `OPENCODE_SESSION_ID` from the tool shell. Pipe
  `opencode session export "$OPENCODE_SESSION_ID" --sanitize` into a local
  JSON filter (drop `--sanitize` on older versions). Verify `.info.id`
  and read the current turn's latest assistant message. In v2 exports, look
  for `.messages[]` with `type == "assistant"` and use
  `model.providerID`/`model.id`. In legacy exports, check
  `.messages[].info.role == "assistant"` and use
  `info.providerID`/`info.modelID`. Keep the provider prefix for normalization.

Return only the relevant metadata from these lookups. If a current-turn record
is missing or stale, check the active client model or use an explicit model
ID from the user. A configured default, an earlier turn's model, and the
most recently modified session file are insufficient on their own.

For delegated work, use the model recorded in the run report for that
contribution. If any required model ID remains unverified, use the client's
question tool, when available, to ask the user for the exact ID. Wait for
confirmation before committing. If the question tool is unavailable or
the answer does not establish the exact ID, stop before `git commit` and
tell the user which ID is missing. Every required `Assisted-by` trailer
must contain a verified model ID.

Use the canonical model ID in the trailer. Before running `git commit`,
normalize every confirmed `Assisted-by` model ID, including your own and any
copied from a run report. The normalizer can echo an unknown input unchanged,
so its output alone doesn't establish that an ID is valid. If available, use
the shared offline normalizer on the model part only:

~~~~ bash
python3 "$HOME/.agents/skills/cross-subagents/scripts/models.py" normalize-id -- "openai/gpt-6.2-sol-fast"
~~~~

This prints `gpt-6.2-sol`; the trailer is `Assisted-by: OpenCode:gpt-6.2-sol`.
If the command is unavailable, apply that known alias explicitly and use
confirmed canonical IDs for other models. Do not blindly strip suffixes such
as `-fast`, `-flash`, `-plus`, or `-preview`: they can be part of a model's
name. Inspect the final trailer block and deduplicate by agent and canonical
model after normalization.

For example:

~~~~
Assisted-by: OpenCode:qwen3.6-plus
Assisted-by: OpenCode:gpt-6.2-sol
Assisted-by: Claude Code:claude-sonnet-4-6
Assisted-by: Gemini CLI:gemini-3.1-pro-preview
Assisted-by: Codex:gpt-5.5
~~~~
