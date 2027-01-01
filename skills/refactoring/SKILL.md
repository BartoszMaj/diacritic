---
name: refactoring
description: Refactor existing code safely in small, behavior-preserving steps, and decide whether a refactor is worth doing now. Use whenever the user asks to refactor, clean up, tidy, restructure, simplify, untangle, or de-duplicate code, asks "should I refactor this?", or wants messy code cleaned up before adding a feature, while fixing a bug, or during a code review.
---

# Refactoring

Refactoring changes the structure of code and keeps its behavior the same. Work as a series of small changes. Each one leaves the code slightly better and the program still working.

## 1. Decide whether to refactor now

| Situation | What to do |
|---|---|
| First time writing something | Write it. |
| Second similar occurrence | Note the repetition and leave it. Two cases rarely show what the right abstraction is. |
| Third similar occurrence | Refactor. |
| Adding a feature to messy code | Refactor the code the feature touches first, then add the feature. Clean code is easier to understand and to change. |
| Fixing a bug in messy code | Clean up the area where the bug hides so that the cause is easier to see. Fix the bug as a separate change. |
| Reviewing code | Suggest simple cleanups for the author to make now. Describe and size the larger ones so the author can plan them. Edit the code only if asked to. |

If the user has explicitly asked for a refactor, that decision is made. Go to step 2. For a whole module or codebase, or a refactor that several agents should carry out, use `refactoring-orchestrator` if it is available.

If none of these situations applies, say so and leave the code alone. Limit the refactor to the code the task touches, and report problems you notice elsewhere without fixing them.

## 2. Establish a baseline

1. Read the code, its callers, and its tests.
2. Check the working tree for uncommitted changes, so your edits stay distinguishable from the user's.
3. Run the existing tests and record the result. If some already fail, tell the user before you start. Otherwise you cannot tell their failures from yours.
4. If the code has no meaningful coverage, write tests that capture what it does now, through its public interface. Include behavior that looks wrong: report it, and leave it in place during the refactor.

If tests cannot be run or written, tell the user what is unprotected. Keep to low-risk changes such as renames and extractions unless they agree to more.

## 3. Refactor in small steps

Name the specific problem first (for example, "this method does validation and persistence") and list the steps that address it.

These companion skills have the steps for specific techniques. Use them if they are available:

| Need | Skill |
|---|---|
| Work out what is wrong | `code-smells` |
| Review a change, or check a finished refactor | `design-review` |
| Change the inside of a method | `composing-methods` |
| Move code between classes or modules | `moving-features` |
| Change how data is represented and protected | `organizing-data` |
| Untangle branching logic | `simplifying-conditionals` |
| Change names, parameters, and signatures | `simplifying-method-calls` |
| Change class hierarchies and shared interfaces | `generalization` |
| Decide on, apply, or remove a design pattern | `design-patterns` |

For each step:

1. Make one refactoring: one rename, one extraction, one move.
2. Run the relevant tests.
3. If they pass, continue. If they fail, see "When a test breaks".

Avoid merging several refactorings into one large change, especially under time pressure. When a large change breaks something, the cause is hard to find, and the result is often no cleaner than the original.

When the user wants commits, commit after each coherent step that passes.

### Keep new functionality out

Do not add features, fix bugs, or change outputs, error behavior, or public interfaces as part of a refactor. Mixed changes make it impossible to check that behavior was preserved. If the task needs both, separate them, at least into different commits. Raise any bug you find and handle it as its own change.

### When a test breaks

Find out which of these happened before editing anything:

- **The refactor introduced an error.** Fix the code or undo the step. Leave the test as it is. This is the default assumption.
- **The test is too low-level.** It checks internals, such as a private method that moved, while observable behavior is unchanged. Refactor the test, or replace it with a higher-level one that describes behavior (BDD style). Tell the user which tests changed and why.

Never weaken, skip, or delete a test just to get a passing run.

### When small steps do not help

Some code is tangled enough that local improvements leave the whole just as bad. Stop and propose rewriting that part. A rewrite needs tests in place first and a substantial block of time, so get the user's agreement before starting one.

## 4. Check the result

The refactor is done when all three hold:

- [ ] **The code is cleaner.** Compare the diff with the problem you named in step 3. If the code is no easier to read or change, work out why, and revise or revert it.
- [ ] **No functionality was added or changed.** Reread the diff for altered conditions, defaults, ordering, error handling, and side effects.
- [ ] **All existing tests pass.** Run the full suite, plus the project's linter and type checker if it has them.

Then report:

- What was wrong and what changed
- Test results before and after, with counts
- Tests that were added or modified, with reasons
- Bugs or further cleanup found and left alone

## Sources

- [When to refactor](https://refactoring.guru/refactoring/when)
- [How to refactor](https://refactoring.guru/refactoring/how-to)

To identify a problem or look up the mechanics of a specific technique, see [Code smells](https://refactoring.guru/refactoring/smells) and the [refactoring catalog](https://refactoring.guru/refactoring/catalog).
