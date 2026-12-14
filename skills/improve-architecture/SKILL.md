---
name: improve-architecture
description: Scan a codebase for deepening opportunities, present them as a visual HTML report, then implement the ones you pick or send them to a ticket desk.
disable-model-invocation: true
argument-hint: "[area to focus on]"
---

# Improve Architecture

Find the shallow modules. Propose deep ones. You decide what ships.

Propose refactors that turn shallow modules into deep ones, for testability and AI-navigability. Use the vocabulary in [GLOSSARY.md](GLOSSARY.md) exactly. Change no code, ADRs, or docs until the user picks "Implement now".

## Setup

When the person asks to set up improve-architecture or its ticket desk, do only this. Pick the interpreter as in step 1 of [Send to ticket desk](#send-to-ticket-desk), then run `<python> "<skill-dir>/scripts/send_ticket.py" --init`, where `<skill-dir>` is the folder this SKILL.md is in. It creates `~/.config/aceology/.env` from [.env.example](.env.example) and never overwrites an existing one. Give the person the path it prints, and tell them to fill in each desk's URL, header, and key, plus the `OWNER_` lines that route their GitHub owners to a desk. Never read or fill in that file yourself.

## Explore

- Start with the area in `$ARGUMENTS`. Otherwise find the hot spots in `git log --oneline --name-only` and start there. If changes are scattered, widen the net.
- Read ADRs, architecture docs, the domain glossary, and `CLAUDE.md`/`AGENTS.md` first. Don't reopen a recorded decision without new evidence.
- Judge real call paths and tests, not directory names. On a large codebase, delegate the walk to an exploration sub-agent if your tool has one.
- Apply the deletion test to every suspect module. Look for pass-throughs, leaks across seams, duplicated business rules, hypothetical seams, circular dependencies, and changes that touch many unrelated files.

## Validate

Keep a candidate only if it survives:

- Is it a real problem, not a preference? Differing from a common pattern isn't wrong. More modules, files, or layers aren't better.
- Would a skeptical maintainer accept the `path:line` evidence alone?
- Does it fix the root cause? Is there a simpler fix, including deleting code?
- Is it worth the cost, without making another part harder to understand?
- Is it clear of ADRs, framework limits, and team conventions?

Rate survivors **Strong**, **Worth exploring**, or **Speculative**. Never pad the list. If nothing survives, say so and stop.

## Report

Write one HTML file to the OS temp directory, never the repo, named `architecture-review-<repo>-<YYYYMMDD-HHMMSS>.html`. Follow [HTML-REPORT.md](HTML-REPORT.md).

- **Header:** three bullets: overall assessment, biggest friction, top pick.
- **Cards:** numbered #1, #2… and ranked by value, effort, risk, and confidence. Each has a collapsed **Evidence & scope** with `path:line` evidence, root cause, files to change, behavior to preserve, verification, risks, and effort (S/M/L).
- **Top recommendation:** which to tackle first, and why.
- Diagrams show the real code. Never invent relationships. Skip interface designs and code unless the proposal needs them.

Open the report and give its absolute path. In chat, give one line per finding, the top pick, and any significant uncertainty.

## Decide

Ask what to do with each finding:

1. **Implement now**
2. **Send to ticket desk**

Allow any mix, like "implement #1, send #2 and #3". Leave unmentioned findings alone. Wait for the answer.

### Implement now

Confirm scope and exclusions in one line. Then write a contract from the finding's Evidence & scope, with these headings:

- **Context:** what the module does and why it matters.
- **Problem:** the friction, with `path:line` evidence.
- **Proposed change:** the deeper module and its interface.
- **Scope:** In, Out, and Preserve (behavior that must not change).
- **Acceptance criteria:** checkable statements.
- **Verification:** commands to run, and what passing looks like.
- **Risks:** what could break, and how you'd notice.

Delegate the contract to a sub-agent if your tool has one. Verify with the project's tests, type checks, and linters. Never expand scope. If the plan proves impractical, stop and report.

### Send to ticket desk

An external service receives each finding as JSON and files the ticket. It can't see the code, so every finding must stand alone: inline the evidence and never reference the temp report.

[scripts/send_ticket.py](scripts/send_ticket.py) chooses the desk by the GitHub owner of the `origin` remote, from desks configured only in `~/.config/aceology/.env` (created by [Setup](#setup)). That file is one per person and never lives in a repo. If the owner has no complete desk, the script refuses: a finding sent to another organization's desk leaks its code. Never read, print, or edit that `.env`.

1. Pick the interpreter once: run `python --version`, then `py --version`, then `python3 --version`, and use the first command that prints `Python 3`.
2. For each finding to send, use your file-writing tool to write it as JSON to `architecture-finding-<repo>-<n>.json` in the OS temp directory, where `<n>` is the finding number:

   ```json
   {
     "repo": "owner/name",
     "title": "Merge OrderService into OrderRepository",
     "strength": "Strong",
     "problem": "What hurts, and why a maintainer would agree.",
     "evidence": [
       {"path": "src/orders/service.ts", "line": 42, "note": "Every method forwards to the repository unchanged."}
     ],
     "proposed_change": "The deeper module and its interface.",
     "scope": {"in": "What to change.", "out": "What not to touch.", "preserve": "Behavior that must not change."},
     "acceptance_criteria": ["A checkable statement."],
     "verification": "Commands to run, and what passing looks like.",
     "risks": "What could break, and how you'd notice.",
     "effort": "M"
   }
   ```

   - `repo`: the `origin` remote's `owner/name`.
   - `title`: imperative, at most 80 characters. `strength`: Strong, Worth exploring, or Speculative. `effort`: S, M, or L.
   - `evidence`: one entry per `path:line`, with `line` as a number. `acceptance_criteria`: one checkable statement per entry.
3. From inside the reviewed repository, run `<python> "<skill-dir>/scripts/send_ticket.py" "<finding-file>"` once per finding, where `<skill-dir>` is the folder this SKILL.md is in.

On a 2xx response it prints `sent to <desk> desk: HTTP <code>` and deletes the file. Otherwise it keeps the file and prints why. If it names a problem in the finding, fix the file and run it again. If it says the `.env` is missing, give the person the path it printed and offer to run [Setup](#setup). For any other refusal or failure, stop and tell the user. Never send a finding any other way.

Report the changed files and test results. For each finding sent to the desk, give the script's output, including the response body on failure.
