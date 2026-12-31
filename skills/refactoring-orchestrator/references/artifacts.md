# Artifacts

## Contents

- [Run directory](#run-directory)
- [run.md](#runmd)
- [Findings](#findings)
- [Change proposal](#change-proposal)
- [plan.json](#planjson)
- [plan.md](#planmd)
- [Pull request description](#pull-request-description)

## Run directory

Put it in the main checkout, at `.refactoring/<date>-<slug>/`, and give subagents its absolute path. Their worktrees do not contain it.

```text
.refactoring/2026-01-15-billing/
├── run.md            scope, baseline, branches, log of what happened
├── findings/         one file for each analyst
├── changes/          one proposal for each change: CH-01.md, CH-02.md
├── plan.json         the changes, their files, order, and status
├── plan.md           the plan for the user
├── reviews/          one file for each reviewer and round
├── scratch/          experiments and generated files, deleted at the end
└── pr.md             the pull request description
```

Keep it out of git by adding `.refactoring/` to the `info/exclude` file in the directory that `git rev-parse --git-common-dir` prints. Create the `info` folder and the file if they do not exist. This leaves the project's `.gitignore` alone. Commit the files only if the user wants them in the repository.

Do not write secrets or personal data from the code into these files.

## run.md

```markdown
# Refactoring run: <slug>

- **Goal:** <the user's request, in their words>
- **Scope:** <paths>
- **Base:** <branch> at <commit>
- **Integration branch:** <name>, worktree at <absolute path>
- **Phase:** analyze

## Baseline
| Check | Command | Result | Time |
|---|---|---|---|

## Log
- <time> <what happened, or what was decided and why>
```

Update the phase and the log as you go. This is what another session will read.

## Findings

One file for each analyst, `findings/<lens>.md`:

```markdown
### F-<lens>-01: <problem in one line>
- **Where:** src/billing/invoice.ts:42-88
- **Evidence:** <what the lines show, and any search or git history that supports it>
- **Cost:** <the change or reading task this makes harder>
- **Treatment:** <named technique, applied to what>
- **Risk:** low | medium | high, because <reason>
- **Callers checked:** <how, and what was found>
```

The file ends with three lists: candidates left alone and why, bugs noticed, and parts of the scope that were not read.

## Change proposal

`changes/CH-01.md`. The implementer gets this file and little else, so it has to be complete.

```markdown
# CH-01: <what changes, as an instruction>

- **Findings:** F-methods-02, F-data-01
- **Problem and cost:** <two or three sentences>
- **Technique:** <name>, from the `<skill>` skill
- **Files:** <every file to edit, create, or delete>
- **Depends on:** <IDs, or none>
- **Risk:** low | medium | high, because <reason>

## Steps
1. <small step that leaves the tests passing>

## Must stay the same
- <public names, stored formats, error types, order of effects, odd behavior that callers may rely on>

## Tests
- **Protects this now:** <test files and what they cover>
- **Run after each step:** <command>

## Done when
- <what a reviewer can check>
```

Set the risk by what could go wrong after the planned tests are in place:

- **High:** the change alters a public API (removing a parameter that is ignored counts), a stored format, locking, or an access check, or the code cannot be tested before it changes.
- **Medium:** several files, or code where a mistake is costly, such as money or permissions, with tests that cover it.
- **Low:** one file, with tests that cover it, and no outside effect.

## plan.json

```json
{
  "base": "<commit>",
  "changes": [
    {
      "id": "CH-01",
      "title": "Add tests for invoice totals",
      "files": ["test/invoice.test.ts"],
      "depends_on": [],
      "risk": "low",
      "status": "approved"
    },
    {
      "id": "CH-02",
      "title": "Split Invoice.finalize into steps",
      "files": ["src/billing/invoice.ts"],
      "depends_on": ["CH-01"],
      "risk": "medium",
      "status": "approved"
    }
  ]
}
```

- **files:** paths from the root of the repository, including new and deleted files. A path that ends in `/` covers the whole directory. Include shared files that the change needs, such as an index of exports.
- **depends_on:** changes whose result this one needs. Two changes that only share a file need no dependency, because `check` already puts them in different waves. A dependency would also block one if the user rejects the other.
- **status:** `proposed`, `approved`, `rejected`, `in_progress`, `integrated`, or `dropped`.

```bash
python3 <skill>/scripts/plan.py check plan.json [--max 4]
python3 <skill>/scripts/plan.py scope plan.json CH-02 --worktree <path> --base <integration branch>
```

`check` validates the plan and prints the remaining waves. `scope` lists files that the change touched outside its proposal, including uncommitted ones, and exits with an error if there are any.

## plan.md

Short enough to read in a few minutes:

```markdown
# Refactoring plan: <scope>

**In short:** <the main problem, and what the plan does about it>

| Change | Benefit | Files | Risk | Depends on |
|---|---|---|---|---|
| [CH-01](changes/CH-01.md): <title> | <what gets easier> | 1 | low | none |

**Order:** wave 1: CH-01, CH-03. Wave 2: CH-02.

**Not now:** <findings left out, and why>

**Bugs noticed, not fixed:** <file, line, and effect>

**Not covered:** <parts not read, code without tests>
```

## Pull request description

Follow the project's template if it has one. Leave out agent names, internal IDs that mean nothing to a reader, and anything private.

```markdown
<What was hard before, and what is easier now, in two or three sentences. Behavior is unchanged.>

## Changes
One commit for each, in the order to review:
1. <commit title>: <what and why>

## How behavior was checked
- <check>: <result before> before, <result after> after
- <comparison of old and new, with the number of cases, if there was one>

## Look closely at
- <the riskiest parts, and why>
- <any small difference in behavior that was accepted>

## Not included
- <changes dropped or left for later, and why>
- <bugs noticed and not fixed>
```
