# diacritic

Skills for AI coding agents. Each skill is a folder of instructions that an agent loads when a task calls for it.

## Skills

The skills come in two plugins, which you can install separately.

### diacritic: refactoring and design

Use `refactoring` for a change to a few files, and `refactoring-orchestrator` for a large one. Use `design-review` to review a change. The others cover specific problems and techniques.

| Skill | What it does |
|---|---|
| [code-smells](skills/code-smells/SKILL.md) | Finds code smells, checks each against its known exceptions, and reports which to fix first and with which refactoring. Does not edit code. Based on [Code Smells](https://refactoring.guru/refactoring/smells) from Refactoring.Guru. |
| [design-review](skills/design-review/SKILL.md) | Reviews the structure and design of a diff, branch, or pull request through eight lenses that cover all the skills in this table, checks that a refactor kept behavior the same, and ranks what to fix before the merge, now, or later. Does not edit code. |
| [composing-methods](skills/composing-methods/SKILL.md) | Breaks up and clarifies long or tangled methods with nine techniques, such as Extract Method and Replace Temp with Query, each with the checks that keep behavior the same. Based on [Composing Methods](https://refactoring.guru/refactoring/techniques/composing-methods) from Refactoring.Guru. |
| [moving-features](skills/moving-features/SKILL.md) | Moves methods, fields, and responsibilities to the class or module where they belong with eight techniques, such as Extract Class and Hide Delegate, and checks callers, inheritance, and stored data first. Based on [Moving Features between Objects](https://refactoring.guru/refactoring/techniques/moving-features-between-objects) from Refactoring.Guru. |
| [organizing-data](skills/organizing-data/SKILL.md) | Replaces magic numbers, type codes, and positional arrays with clear types, encapsulates fields and collections, and untangles links between classes, using fifteen techniques. Keeps stored data unchanged. Based on [Organizing Data](https://refactoring.guru/refactoring/techniques/organizing-data) from Refactoring.Guru. |
| [simplifying-conditionals](skills/simplifying-conditionals/SKILL.md) | Flattens and clarifies nested ifs, long chains, control flags, and repeated null checks with eight techniques, while keeping the order and outcome of every path. Based on [Simplifying Conditional Expressions](https://refactoring.guru/refactoring/techniques/simplifying-conditional-expressions) from Refactoring.Guru. |
| [simplifying-method-calls](skills/simplifying-method-calls/SKILL.md) | Improves method names, parameters, return values, visibility, and error handling with fourteen techniques, and moves callers over without breaking them. Based on [Simplifying Method Calls](https://refactoring.guru/refactoring/techniques/simplifying-method-calls) from Refactoring.Guru. |
| [generalization](skills/generalization/SKILL.md) | Moves members up and down class hierarchies, adds or merges levels, and switches between inheritance and delegation with twelve techniques, such as Pull Up Method and Extract Superclass. Says when a hierarchy is not needed. Based on [Dealing with Generalization](https://refactoring.guru/refactoring/techniques/dealing-with-generalization) from Refactoring.Guru. |
| [design-patterns](skills/design-patterns/SKILL.md) | Decides whether a design pattern is worth its cost, picks among the 22 classic patterns or a lighter language feature, and applies or removes one without changing behavior. Recommends first and edits code only when asked. Has Ruby and TypeScript examples for every pattern. Based on [Design Patterns](https://refactoring.guru/design-patterns) from Refactoring.Guru. |
| [refactoring](skills/refactoring/SKILL.md) | Decides whether a refactor is worth doing now, then carries it out in small steps that preserve behavior, with tests run after each one. Based on [When to refactor](https://refactoring.guru/refactoring/when) and [How to refactor](https://refactoring.guru/refactoring/how-to) from Refactoring.Guru. |
| [refactoring-orchestrator](skills/refactoring-orchestrator/SKILL.md) | Runs a large refactoring with several subagents: parallel analysis, a plan you approve, implementation in separate worktrees, a round of reviews, and one combined pull request. Uses the other skills for the techniques. |

### diacritic-workflow: everyday development work

| Skill | What it does |
|---|---|
| [review-loop](plugins/workflow/skills/review-loop/SKILL.md) | Reviews a branch or pull request with several independent reviewers, confirms each finding, fixes the real ones in separate worktrees, and reviews again. Only reports if you ask only for a review. |
| [address-review](plugins/workflow/skills/address-review/SKILL.md) | Works through the comments on a GitHub pull request: checks each one, fixes what is real, pushes, and replies in the thread with the commit or the evidence. |
| [parallel-tickets](plugins/workflow/skills/parallel-tickets/SKILL.md) | Sorts tickets into ready, blocked, and unclear, then works on the ready ones at the same time, each with its own agent, worktree, branch, and pull request. |
| [docs-first](plugins/workflow/skills/docs-first/SKILL.md) | Makes the agent look up settings, flags, and API behavior before it answers, and name the source. |
| [documenting-web-apps](plugins/workflow/skills/documenting-web-apps/SKILL.md) | Writes a printable user manual by signing in to the app as each role and walking through every flow, with screenshots. |

`address-review` needs the [GitHub CLI](https://cli.github.com/), and `documenting-web-apps` needs a tool that controls a browser.

## Install

### Claude Code

Run these inside Claude Code:

```text
/plugin marketplace add BartoszMaj/diacritic
/plugin install diacritic@diacritic
/plugin install diacritic-workflow@diacritic
```

Install one or both.

Skills load automatically when a request matches. To run one directly, type its name with the plugin prefix, for example `/diacritic:refactoring` or `/diacritic-workflow:review-loop`.

To get later changes, run these in a terminal. The first refreshes the list of plugins, and the others update the ones you installed:

```bash
claude plugin marketplace update diacritic
claude plugin update diacritic@diacritic
claude plugin update diacritic-workflow@diacritic
```

Then run `/reload-plugins` in Claude Code, or restart it. To get changes automatically, type `/plugin`, open the Marketplaces tab, select `diacritic`, and turn on auto-update.

### Other agents

The [`skills`](https://github.com/vercel-labs/skills) CLI installs to Cursor, Codex, OpenCode, Claude Code and others. It needs Node.js 22.20 or later.

```bash
npx skills add BartoszMaj/diacritic
```

Add `--list` to see the available skills, or `--skill refactoring` to install only one.

## Add a skill

1. Create `skills/<name>/SKILL.md`, or `plugins/workflow/skills/<name>/SKILL.md` for the workflow plugin, with `name` and `description` in the frontmatter.
2. Add it to the table above.
3. Run `claude plugin validate .` and `claude plugin validate plugins/workflow` from the repo root.

## License

[MIT](LICENSE)
