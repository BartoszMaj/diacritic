---
name: review-loop
description: Review a branch or pull request with several independent reviewers in parallel, check every finding against the code, fix the confirmed ones in isolated worktrees, run the full tests after each fix, and review again until nothing serious is left. Use whenever the user asks to review a branch, a pull request, or their changes, wants a thorough or multi-perspective review before a merge, asks to review and fix a branch or PR, wants a review loop, or wants several reviewers on a change. Reports without editing when the user asks only for a review. To answer comments that people already left on a pull request, use the address-review skill.
---

# Review loop

You coordinate. Reviewers find problems, you confirm them, fixers solve them in worktrees of their own, and you bring the fixes together one at a time. Do not pass on a finding you have not checked.

The briefs for reviewers and fixers are in [references/briefs.md](references/briefs.md). `scripts/agents.py` shows which fixers have gone quiet. It needs only Python 3.

## Choose how far to go

| The user asked for | Do |
|---|---|
| A review | Steps 1 to 3, then report. Edit nothing |
| A review and fixes | All steps, on the local branch. Ask before you push |
| The same, and told you to push | All steps, then push to the branch |

Posting findings or replies on a pull request is separate. Do it only if the user asked.

Match the number of agents to the change, because each one costs time and money:

| Change | Reviewers |
|---|---|
| Small, under about 100 lines | One, or two if it touches money, permissions, or stored data. Combine the lenses |
| Medium | Three |
| Large, or in a risky area | Four or five |

If you cannot start subagents, go through the lenses yourself, one at a time, starting from the diff. Tell the user that nobody independent reviewed the change.

## 1. Prepare

1. **Read the project's instructions** for branches, commits, checks, and code style. They win over this skill.
2. **Find the change.** Run `git fetch`. For a pull request, read its description, its base, and its head. For a branch, find the branch it will merge into. Do not assume that it is `main`. The change is `git diff origin/<base>...HEAD`. A local base branch is often old, and would add other people's changes.
   - **Uncommitted work:** the diff leaves it out. If the user wants it reviewed, use `git diff $(git merge-base origin/<base> HEAD)` and the untracked files. If they also want fixes, ask them to commit it first.
3. **Choose where to work.** Compare the local head with the remote branch.
   - **A pull request from a fork.** Its branch is not on `origin`, and `origin` may have a branch with the same name, such as `main`. **Never push it to `origin`.** Get it with `git fetch origin pull/<number>/head`, then `git worktree add --detach <path> FETCH_HEAD`. Push with `git push <address of the fork> HEAD:refs/heads/<head branch>`. Before you offer fixes, check `gh pr view <number> --json isCrossRepository,maintainerCanModify,headRepository,headRepositoryOwner` to see where it lives and whether you can push to it.
   - **Clean checkout, same commit:** work there. If it is only behind, pull first. If it is both ahead and behind, ask.
   - **Local commits that are not pushed:** they are part of the change. Name them when you ask to push, because a push publishes them too.
   - **Uncommitted work, or another branch is checked out:** leave the checkout alone. Git does not allow the same branch in two worktrees, so detach it: `git worktree add --detach <path> <commit>`. Use the local head if it has commits that are not pushed, otherwise `origin/<branch>`. Bring the fixes together there, and push with `git push origin HEAD:refs/heads/<branch>`. The user's local branch is then behind, so tell them. Never stash, reset, or force to get around this.
4. **Learn what the change is for,** from the description, the ticket, and the commits.
5. **Run all the checks once** and record the results with counts. If the change comes from someone outside the project, first read what it does to scripts, dependencies, and test setup, and ask before you run anything, because it runs with the user's access. If you only review, skip checks that are slow. If tests already fail, record which ones.
6. **Create a run directory** outside the repository, or in an ignored folder. Status files and notes go there, so that they can never end up in a commit. Create a `status` folder in it.

## 2. Review

Pick the lenses that fit the change, and start all the reviewers in one message.

| Lens | Looks for |
|---|---|
| Correctness | Wrong results, missed cases, broken callers, errors that get lost |
| Security | Missing permission checks, access to other people's data, unsafe input, leaked secrets |
| Data | Partial writes, races, migrations that lose data or cannot be undone, slow or repeated queries |
| Tests | New paths without a test, tests that cannot fail, mocks that hide the problem |
| Interface | Changes that break clients, missing loading and error states, accessibility |
| Quality | Duplication, needless complexity, names, code that ignores the project's own helpers |

Correctness always runs. If the `design-review` skill from the `diacritic` plugin is available, give its path to the quality reviewer. Give each reviewer the diff, the purpose of the change, and its lens. Leave out your own opinion and the other reviewers' findings, so that they stay independent.

## 3. Confirm the findings

1. **Merge duplicates.** If several reviewers report the same problem, keep one entry.
2. **Check each one yourself.** Open the lines, follow the callers, and run something that shows the failure where you can. A finding needs an input or a situation, and the wrong result that follows. Agreement between reviewers is not proof.
3. **Decide the severity yourself:**

| Severity | Meaning |
|---|---|
| Blocker | Must not be merged: wrong results in normal use, lost data, a security hole, a broken build |
| Should fix | Wrong results only in unusual cases, or missing tests for risky code |
| Minor | Better, but the change is fine without it |

4. **Drop what you cannot confirm,** and keep it in the report with the reason. Separate problems that were there before this change.

If you only review, report now. Otherwise show the user the confirmed list, and continue with the blockers and the "should fix" entries. Leave the minor ones in the report.

Some fixes need a decision about the product, the scope, or a public interface. If there is an obvious safe choice, and the user will see it before the push, take it and name it when you ask to push. Otherwise leave the finding open, do the rest, and ask at the end.

## 4. Fix

If all the fixes together are a few lines, make them yourself in the place you chose in step 1. Work as the fixer brief says: a failing test first, and one commit for each finding. Run the full checks, and go on to step 6. The next review is still independent. Otherwise:

1. **Group the findings by file.** Findings that touch the same file go to the same fixer. If all of them fit in one group, use one fixer.
2. **Give each group a worktree and a branch** from the current head of the branch under review: `git worktree add -b <fix branch> <path> <commit>`. Prepare what the worktree needs: dependencies, generated files, and a port or database of its own if tests would collide. Do not copy or print secrets. If tests need them, ask the user.
3. **Start the fixers in one message,** up to about four. Each one writes a failing test first, makes the smallest fix, and commits.

**Watch for fixers that stop.** This matters only if you can act while they run. Each one writes a small status file when it moves to a new step. Run this when a fixer has been quiet for longer than you expect:

```bash
python3 <skill>/scripts/agents.py <run directory>/status --stale 15
```

Compare the list with the fixers you started, because one that never began has no file. "Stale" means that you should look. A long test run looks the same as a stuck agent. Read the diff and the output in its worktree, then help it, finish a small remainder yourself, or start a new fixer in the same worktree with what you learned. Before you start a new one, make sure that the old one has stopped.

## 5. Bring the fixes together

For one finding at a time, in the order the fixer made the commits:

1. Read its diff. It should fix the finding and do nothing else, and no test may be weakened.
2. `git cherry-pick <commit>` onto the branch under review. If a finding has several commits, pick all of them in order.
3. Run the full checks. If they take very long, run the related ones here, and the full set after the last fix.
4. If something fails, undo this fix before you continue: `git cherry-pick --abort` during a conflict, or `git revert --no-edit <commit>` after it was applied, for all its commits, newest first. Send the failure to the fixer, and try once more. After a revert, pick all the commits for that finding again, not only the new one, because the new one builds on the others. If it fails again, leave the finding open and report it.

Remove the worktree and the fix branch when the commits are in. Git does not see a cherry-picked branch as merged, so confirm that the change is there before you force the deletion.

## 6. Review again

Start fresh reviewers on the commits since the last round, with the list of findings those commits should solve, and the list of those you left open on purpose. They answer two questions: is each finding solved, and did a fix break something else? For a small set of fixes, one reviewer is enough.

Confirm what they find as in step 3, and return to step 4 if a blocker or "should fix" entry is open. Minor ones go into the report. Stop after three rounds. If serious problems still appear, the change probably needs a different design, and that is a conversation with the user.

## 7. Finish

1. Compare the last full checks with the first run. Run them again if anything changed since.
2. Look at `git log --oneline origin/<branch>..HEAD`. It lists everything a push would publish: your fixes, and any commits the user had not pushed. For a branch that was never pushed, compare with `origin/<base>`. For a fork, compare with the head of the pull request.
3. Push if the user approved exactly that. If the list contains the user's own commits, ask about those even if they told you to push. Use a normal push. If it is rejected because the branch moved, bring in the new commits and run the checks again.
4. If a fix answers a comment on the pull request, tell the user. Use the `address-review` skill for the replies, if it is available and the user wants them.

Clean up the run directory and the worktrees you created. If the fixes are in a detached worktree and were not pushed, give them a branch first with `git branch <name> <commit>`, and tell the user the name. Commits without a branch are lost when the worktree goes.

Never merge the pull request.

## Report

Start with the result: ready to merge, or not, and why. Then give:

- **Fixed:** the finding, its severity, how you confirmed it, and the commit
- **Choices:** what you decided for the user, and where to change it
- **Open:** the finding, and why it is still open
- **Dropped:** what the reviewers reported and you rejected, with the reason
- **Checks:** the counts before and after
- **Not verified:** what nobody could test, and which lenses did not run

Offer to file tickets for what stays open. Do not create them unasked.
