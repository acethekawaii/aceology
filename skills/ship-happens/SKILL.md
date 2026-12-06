---
name: ship-happens
description: Commit and push changes in one commit per affected repository. Fuck atomic commits.
disable-model-invocation: true
argument-hint: "[branch] [instructions]"
---

# Ship Happens

Seven features. One commit. Zero pull requests.

- Only process repositories modified during the current session. Skip untouched repositories, unless explicitly instructed otherwise.
- Include current-session and pre-existing uncommitted changes by default. Exclude only changes not intended for version control, such as local-only scripts, temporary files, and secrets. Preserve uncertain changes and report them.
- Create exactly one commit per eligible repository with intended changes, regardless of how many features or fixes are included.
- Push directly to each repository's current branch or the branch specified in `$ARGUMENTS`. Safely handle branch overrides without carrying unrelated commits or disturbing excluded changes.
- Commit and push without redundant confirmation.

Report commit messages, target branches, push results, exclusions, and blockers.