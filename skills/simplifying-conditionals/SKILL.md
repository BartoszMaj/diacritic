---
name: simplifying-conditionals
description: Make branching logic easier to follow without changing what it does, using Decompose Conditional, Consolidate Conditional Expression, Consolidate Duplicate Conditional Fragments, Remove Control Flag, Replace Nested Conditional with Guard Clauses, Replace Conditional with Polymorphism, Introduce Null Object, and Introduce Assertion. Use whenever the user wants to flatten or untangle nested ifs, simplify a long if/else chain or switch, use early returns, clean up boolean flags in loops, remove repeated null checks, merge conditions that do the same thing, or make a hidden assumption explicit, even if they do not name the technique.
---

# Simplifying conditionals

Conditionals tend to grow one case at a time until nobody can say which path runs when. These eight techniques make the paths visible again.

Each technique preserves behavior. Conditionals are easy to change by accident, so before starting, have tests that reach every branch, including the ones where nothing matches. If there are none, write some that capture what the code does now. Comparing the old and new versions on many combinations of inputs, including null and out-of-range values, is a cheap and strong check. Keep a temporary copy of the original for this. Apply one technique at a time and run the tests after each. If the `refactoring` skill is available, follow it for the overall process. If it is unclear what is wrong, start with `code-smells`.

## Choose a technique

| What you see | Use |
|---|---|
| A condition or branch so long that you lose track of it | [Decompose Conditional](#decompose-conditional) |
| Several checks in a row, or nested, with the same result | [Consolidate Conditional Expression](#consolidate-conditional-expression) |
| The same code in every branch | [Consolidate Duplicate Conditional Fragments](#consolidate-duplicate-conditional-fragments) |
| A boolean variable that decides when a loop or function stops | [Remove Control Flag](#remove-control-flag) |
| Special cases nested around the main path | [Replace Nested Conditional with Guard Clauses](#replace-nested-conditional-with-guard-clauses) |
| The same branching on a type or status in several methods | [Replace Conditional with Polymorphism](#replace-conditional-with-polymorphism) |
| The same null check, with the same fallback, in many places | [Introduce Null Object](#introduce-null-object) |
| Code that only works if something is true, and does not say so | [Introduce Assertion](#introduce-assertion) |

### Order for a tangled conditional

1. Write down the current behavior as a table: each combination of conditions, and what happens. This shows unreachable branches and combinations nobody handled, and it can become a table-driven test.
2. Remove control flags.
3. Flatten nesting with guard clauses.
4. Move code that is repeated in every remaining branch out of the conditional. Do this before flattening if the repetition is what makes the nesting hard to follow.
5. Merge checks that have the same result, and name the conditions that are still hard to read.
6. Consider polymorphism or a null object only if the same branching remains in several places.

Stop when a reader can see which path runs and why. Two or three clear branches do not need a class hierarchy.

## Checks that apply to every technique

- **Order of checks:** when two conditions can be true together, the first one wins. Reordering them can change the result, or which error the caller gets. Reorder only if the conditions cannot overlap or have the same outcome.
- **Side effects in conditions:** a condition may assign, advance an iterator, write a log, or call something that changes state. It must run in the same cases, the same number of times. If it blocks the change, separate the part that asks from the part that acts first.
- **Guarded evaluation:** `user && user.active` is safe because of its order. Keep checks ahead of the expressions they protect.
- **Truthiness and null:** in many languages `0`, `""`, and `NaN` count as false, and `null` and `undefined` differ. `if (!x)` and `if (x === null)` are different conditions. Negating a comparison is also risky: `!(a > b)` is not `a <= b` when a value can be `NaN` or undefined.
- **The path with no match:** a missing `else` or `default` is a behavior too. Keep it, and mention it if it looks like an oversight.
- **Fall-through:** a `switch` case without a `break` also runs the next one. Keep that behavior, make it visible with a comment or by writing the result out in full, and mention it if it may be a mistake.
- **Code after the conditional:** an early `return` skips everything below it, including cleanup, logging, and releasing resources.

When you negate a combined condition, flip the operators too: `!(a && b)` is `!a || !b`.

## Decompose Conditional

1. Extract the condition into a function or variable named for what it means: `isHighSeason(date)`, not `isDateAfterJuneAndBeforeSeptember(date)`.
2. Extract each branch into its own method, if it is more than a line or two.
3. Run the tests after each extraction.

This helps with short conditions too, when the name says something that the comparison does not. If `composing-methods` is available, it has the details of extracting safely.

## Consolidate Conditional Expression

1. Check that every condition has the same result, and that none of them has side effects.
2. Combine them. Consecutive checks join with *or*. Nested checks join with *and*.
3. Keep the original order, so that guarded expressions stay guarded.
4. Extract the combined condition and name it for the reason: `isNotEligible()`.
5. Run the tests.

Keep checks separate if they are different rules that only happen to have the same result today, or if a reader needs to see which one applied.

## Consolidate Duplicate Conditional Fragments

1. Compare the repeated code in every branch, including a missing `else`. If some path does not run it, it is not in every branch.
2. If it is at the start of each branch, move it before the conditional. First check that it does not change anything the condition reads, and that the condition has no effect the code depends on.
3. If it is at the end, move it after the conditional. First check that no branch returns or throws before reaching it.
4. If it is in the middle, move it to the start or end of its branch first, if the lines it passes do not depend on it.
5. If it is more than a line or two, consider extracting it. Run the tests.

Code repeated in `try` and `catch` can move to `finally` only if it should also run when an error passes through or the function returns early.

## Remove Control Flag

1. Find where the flag is set and what it stops: the whole loop, the current pass, or the function.
2. Look at what still runs after the flag is set. The rest of that pass normally finishes before the loop checks the flag, and an immediate exit would skip it. If that code also runs on the normal path, it will now appear twice. One short repeated line is a fair price for losing the flag. For more than that, extract it, or keep the flag.
3. Replace the assignment with `break`, `continue`, or `return`.
4. Remove the flag and the checks on it. If the flag is read after the loop, return the answer from an extracted function in its place.
5. Run the tests, including the case where the flag was never set.

With nested loops, `break` leaves only the inner one. Extracting the loops into a function and using `return` is usually clearer than a label. In callback loops such as `forEach`, `return` only ends the current callback. Use a normal loop or a method that can stop early, such as `some` or `find`.

## Replace Nested Conditional with Guard Clauses

1. Find the main path: what the method does when nothing is unusual. Everything else is a special case.
2. Remove side effects from the conditions, or make sure they still run in the same cases.
3. Take the outermost special case. Turn it into a check at the top that returns or throws at once, then remove one level of nesting. Run the tests.
4. Repeat, working inward and keeping the order of the checks.
5. If a result variable was carried to a single `return`, return the value directly where it is known.
6. Merge neighboring guards that have the same result, if they express one rule.

If there is code after the nesting that must always run, use `finally` or the language's equivalent, or extract the nested part into its own method and leave that code in the caller. If the branches are equally normal, an `if`/`else` shows that better than a guard.

## Replace Conditional with Polymorphism

Use this when several methods branch on the same thing, or new cases arrive often. For a single conditional, leave it. If each case only selects a value, use a lookup table.

1. Set up the types. Use an existing hierarchy, or create one. If the value never changes for an object, use subclasses. If it can change, or the class cannot be subclassed, use a separate state or strategy object. If they are available, `organizing-data` has the steps for both, and `design-patterns` has Ruby and TypeScript examples of State and Strategy.
2. If the conditional is part of a longer method, extract it first.
3. Choose one case. Override the method in its type, and copy the branch into it. Remove the branch from the conditional, and run the tests.
4. Repeat for each case. Watch for `switch` cases that fall through, and for one branch that handles several cases.
5. Decide where the default goes. If the old code did nothing or returned a fallback for unknown cases, the base method does the same. If it threw, keep throwing the same error. Make the base method abstract only if no unknown case can reach it.
6. Repeat for the other methods that branch on the same thing.

The conditional that creates the right type remains, and that is fine. In functional code, a map from case to function, or exhaustive matching on a union type, does the same job. Exhaustive matching suits a fixed set of cases, because the compiler points out any that are missing.

## Introduce Null Object

Use this when most callers do the same thing for a missing object. If each caller reacts differently, keep the checks.

1. List every null check for the object and what it does. They should mostly agree.
2. Create a null version with the same interface, whose methods return those defaults. Make it immutable, and share one instance.
3. Give both versions a way to tell them apart, such as `isNull()` or `isGuest`.
4. Change one source of nulls to return the null object. In the same step, change the checks it reaches, because `if (customer)` is now always true. Search for `== null`, `!x`, `x?.`, `x ?? y`, and default values.
5. Remove each check whose fallback matches the null object. Keep the ones that need something different, using `isNull()`.
6. Run the tests, and repeat for the other sources.

Do not let the null object reach storage, API responses, or logs, where null was meaningful. Do not use one where a missing object is an error, because it hides the failure. For one or two checks, optional chaining or a default value is enough.

## Introduce Assertion

1. Find an assumption the code depends on. Comments such as "must be positive" and "never null here" are good clues.
2. Confirm that it is true for every current caller. If it can be false and the code carries on, an assertion changes behavior. Tell the user before adding one.
3. Add the assertion where the assumption starts to matter, with a message that says what was expected. The check must have no side effects, because some languages turn assertions off in production.
4. Remove the comment if the assertion now says the same thing. Run the tests.

Assert only what the code needs in order to work. An assertion is for mistakes by programmers. For bad input, missing files, or anything else a user or another system can cause, throw an exception that callers can handle.

## Report

Tell the user which techniques you applied and where, and the test results before and after. List anything you left alone on purpose, such as a check that looks redundant but guards another. List any branch that cannot be reached, any combination that is not handled, and any existing behavior that looks like a bug. Do not fix bugs as part of the refactor.

## Source

Based on [Simplifying Conditional Expressions](https://refactoring.guru/refactoring/techniques/simplifying-conditional-expressions) from Refactoring.Guru.
