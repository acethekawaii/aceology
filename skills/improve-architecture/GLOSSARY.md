# Glossary

The report and the tickets use these words, and only these. The ideas come from John Ousterhout's *A Philosophy of Software Design* (deep modules) and Michael Feathers' *Working Effectively with Legacy Code* (seams).

| Term | Meaning |
| --- | --- |
| **module** | Anything with an interface and an implementation, at any scale: function, class, file, package, process. |
| **interface** | Everything a caller has to know to use the module. That means names and types, plus invariants, ordering rules, error modes, config, and side effects. |
| **implementation** | The code behind the interface. |
| **depth** | Functionality provided relative to interface size. |
| **deep** | A small interface with a lot of behavior behind it. The goal. |
| **shallow** | An interface nearly as large as the implementation. Callers pay to learn it and get little back. |
| **seam** | A place where behavior can be swapped without editing the code that uses it. Interfaces live at seams. |
| **adapter** | A concrete implementation plugged into a seam. With one adapter the seam is hypothetical. With two, such as production and in-memory for tests, the seam is real. |
| **leverage** | What callers get per unit of interface they learn. One interface serving many call sites is high leverage. |
| **locality** | How much of a change, a bug, or an explanation stays in one place. |

## The deletion test

Imagine deleting the module and inlining its code into every caller.

- If the complexity disappears because the module only forwarded calls, it was shallow. Delete it or merge it.
- If the complexity reappears in N callers, it was earning its keep. Keep it, or deepen it.

## Dependency categories

How the thing behind a seam gets tested. Each report card carries one as a tag.

| Tag | When | How tests cross the seam |
| --- | --- | --- |
| `in-process` | Pure logic or in-memory state. | Call it directly. No seam needed. |
| `local-substitutable` | A real local stand-in exists: SQLite, an in-memory filesystem, a container. | Run the stand-in. |
| `ports & adapters` | You own the interface, and the outside world varies. | Production adapter plus in-memory adapter. |
| `mock` | A third party you don't control. | Mock at a thin seam, and keep logic out of it. |

## Words to avoid

| Don't say | Say |
| --- | --- |
| component, service, unit (meaning module) | module |
| API, signature (meaning interface) | interface |
| boundary | seam |
| layer, wrapper (meaning module) | module |
| "easier to maintain", "cleaner" | name the gain: locality, leverage, depth |
