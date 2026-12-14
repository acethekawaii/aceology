# aceology

a collection of opinionated agent skills inspired by the community and shaped by how I work.

fork it. improve it. make it yours. PRs are welcome!

## installation

### claude code

```bash
claude plugin marketplace add acethekawaii/aceology
claude plugin install aceology@aceology
```

### let your agent install it

simply give your agent the following prompt:

```bash
Install the Aceology plugin from https://github.com/acethekawaii/aceology into my Claude Code setup at user scope. Verify that the skills are available after installation.
```

### grok build (formerly cursor)

for the desktop app. no terminal needed.

1. update the app and sign in.
2. open **Customize** in the sidebar.
3. choose **From GitHub Repository** and enter `https://github.com/acethekawaii/aceology`.
4. click **Install** on aceology, then choose user scope to use it in every project.
5. in agent chat, type `/` and search for a skill, such as `anti-rot`.

## setup

### improve-architecture ticket desk

only needed if you want improve-architecture to send findings to a ticket desk. do it once per machine; plugin updates don't touch it.

1. make sure python 3 is installed (`python --version` or `py --version`).
2. in agent chat, say **"set up improve-architecture"**. it creates your config at:
   - windows: `C:\Users\<you>\.config\aceology\.env`
   - linux/macos: `~/.config/aceology/.env`
3. fill it in:
   - per desk: `DESK_<NAME>_URL`, `DESK_<NAME>_HEADER` (`Authorization`), `DESK_<NAME>_KEY` (`"Bearer <key>"`).
   - per github owner: `OWNER_<owner>=<NAME>`. owners without a line never send; the finding stays in its temp file.

already have a filled-in `.env`? copy it to that path instead. never commit it, it holds your webhook key.

## why these skills exist

there are a lot of great skills out there, but not every skill fits the way i work. i built these skills to address problems i encounter while developing with AI.

### #1: outsourcing the thinking

> agentic coding requires strong supervision, but overuse of agentic coding can weaken the very skills needed to supervise it.
>
> Ramazan Limko, [Don't Outsource the Thinking](https://thirstyexplorer.substack.com/p/dont-outsource-the-thinking)

**the problem.** technology is moving faster than ever, and our understanding of it is not keeping up. the more we delegate to ai, the easier it becomes to ship things we barely understand.

build things, learn how they work. you can only ask for what you can imagine.

**the fix.** make learning part of the development process. use ai not just to build things, but to understand the things you're building.

i've built the [`anti-rot`](skills/anti-rot/SKILL.md) skill that challenges your technical knowledge, exercises your engineering judgment, and introduces new concepts through the work you're already doing.

## skills

<details>
<summary>all skills</summary>

| skill | use it when |
| --- | --- |
| [ship-happens](skills/ship-happens/SKILL.md) | you're done coding and just want to ship. |
| [anti-rot](skills/anti-rot/SKILL.md) | you want the agent to challenge your technical knowledge and reasoning instead of spoon-feeding you answers. |
| [lo-necesito-ya](skills/lo-necesito-ya/SKILL.md) | you're tired, in a hurry, or just want to turn anti-rot off and get straight to the answer. |
| [improve-architecture](skills/improve-architecture/SKILL.md) | you want an evidence-backed architecture review, then to fix what matters now and send the rest to your ticket desk. |

</details>

## license

[MIT](LICENSE).