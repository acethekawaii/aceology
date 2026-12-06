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

## why these skills exist

there are a lot of great skills out there, but not every skill fits the way i work. i built these skills to address problems i encounter while developing with AI.

### #1: outsourcing the thinking

> agentic coding requires strong supervision, but overuse of agentic coding can weaken the very skills needed to supervise it.
>
> Ramazan Limko, [Don't Outsource the Thinking](https://thirstyexplorer.substack.com/p/dont-outsource-the-thinking)

**the problem.** technology is moving faster than ever, and our understanding of it is not keeping up. the more we delegate to ai, the easier it becomes to ship things we barely understand.

build things, learn how they work. you can only ask for what you can imagine.

**the fix.** make learning part of the development process. use ai not just to build things, but to understand the things you're building.

i've built [`/aceology:anti-rot`](skills/anti-rot/SKILL.md) skill that challenges your technical knowledge, exercises your engineering judgment, and introduces new concepts through the work you're already doing.

## skills

<details>
<summary>all skills</summary>

| skill | use it when |
| --- | --- |
| [ship-happens](skills/ship-happens/SKILL.md) | you're done coding and just want to ship. |
| [anti-rot](skills/anti-rot/SKILL.md) | you want the agent to challenge your technical knowledge and reasoning instead of spoon-feeding you answers. |
| [lo-necesito-ya](skills/lo-necesito-ya/SKILL.md) | you're tired, in a hurry, or just want to turn anti-rot off and get straight to the answer. |

</details>

## license

[MIT](LICENSE).