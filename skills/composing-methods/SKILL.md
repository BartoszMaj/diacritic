---
name: composing-methods
description: Restructure the inside of a method or function without changing its behavior, using Extract Method, Inline Method, Extract Variable, Inline Temp, Replace Temp with Query, Split Temporary Variable, Remove Assignments to Parameters, Replace Method with Method Object, and Substitute Algorithm. Use whenever the user wants to break up, shorten, or untangle a long or hard-to-read function, extract or inline a method or variable, name a complicated expression or condition, clean up reused temporary variables or reassigned parameters, or swap an algorithm for a simpler one, even if they do not name the technique.
---

# Composing methods

Long methods hide what they do. These nine techniques make a method short enough and clear enough to read at the level of its intent.

Each technique preserves behavior. Before starting, have passing tests that cover the method, or write some that capture what it does now. If the method has many branches, also keep a temporary copy of the original and compare both versions on a wide range of inputs. Apply one technique at a time and run the tests after each. If the `refactoring` skill is available, follow it for the overall process. If it is unclear what is wrong with the code, start with `code-smells`.

"Method" here includes functions, hooks, and closures. Follow the conventions of the codebase for naming and placement. Give new methods the narrowest visibility that works, and check that their names do not clash with members of a subclass.

## Choose a technique

| What you see | Use |
|---|---|
| A block that does one identifiable job, or has a comment saying what it does | [Extract Method](#extract-method) |
| A method whose body is as clear as its name | [Inline Method](#inline-method) |
| An expression or condition that is hard to read | [Extract Variable](#extract-variable) |
| A variable that only holds a simple expression and is in the way | [Inline Temp](#inline-temp) |
| A variable holding a computed value that blocks an extraction or is computed in several methods | [Replace Temp with Query](#replace-temp-with-query) |
| One variable reused for unrelated values | [Split Temporary Variable](#split-temporary-variable) |
| A parameter that is assigned a new value | [Remove Assignments to Parameters](#remove-assignments-to-parameters) |
| Local variables so entangled that nothing can be extracted | [Replace Method with Method Object](#replace-method-with-method-object) |
| An algorithm that should be replaced as a whole | [Substitute Algorithm](#substitute-algorithm) |

### Order for a long method

Variables are usually what makes extraction difficult, so deal with them first:

1. Split reused variables and stop assigning to parameters.
2. Replace temps with queries where that removes a parameter from a planned extraction.
3. Extract methods, starting with the block that shares the fewest variables with the rest.
4. Name any conditions that are still hard to read with Extract Variable.
5. If the variables still will not separate after step 3, use a method object.

Stop when the method reads clearly. If you cannot give an extracted method a name that says more than its code does, leave that code where it is. A chain of tiny methods that must be read together is harder to follow than one method of moderate length.

## Checks that apply to every technique

Moving an expression can change when it runs, how often it runs, or whether it runs at all. Before moving one, check:

- **Side effects:** does it write state, perform I/O, or consume something such as an iterator, a random number, or the clock? If so, it must still run the same number of times and in the same order.
- **Changing inputs:** is anything it reads modified between the old position and the new one?
- **Short-circuiting and guards:** is it protected by `&&`, `||`, `?:`, or an earlier null check?
- **Cost:** will an expensive call now run more often?
- **Control flow:** does the code contain `return`, `break`, `continue`, `throw`, `await`, or `yield` that affects the surrounding method?
- **Context:** does it depend on `this`, a closure, or an open transaction or lock?

## Extract Method

Move a block into its own method and call it from the original place.

1. Create a method named for what the block achieves, not how.
2. Copy the block into it.
3. Handle each variable the block uses:
   - Declared inside and used only there: it becomes a local of the new method.
   - Declared before the block: pass it as a parameter, or remove it first with Replace Temp with Query.
   - Changed inside and needed afterward: return the new value and assign it in the caller. If several values are needed, choose a different boundary or return them as one meaningful object.
4. If the block exits the surrounding method early, return something the caller can act on, or choose a boundary that leaves the exit in the caller.
5. Replace the block with the call, and run the tests.
6. Look for other places that contain the same code and can call the new method. A repeated line or two inside one method can stay if extracting it would not make the code clearer.

Opposite: Inline Method.

## Inline Method

Replace calls with the method's body and delete the method.

1. Check that no subclass overrides it and that it does not implement an interface or override a parent method. If any of these is true, do not inline it.
2. Find every caller, including tests, reflection, templates, and code outside the repository if the method is public. If you cannot reach them all, keep the method.
3. Replace each call with the body. If an argument is an expression with side effects or real cost and the body uses it more than once, put it in a variable first.
4. Run the tests, then delete the method.

Opposite: Extract Method.

## Extract Variable

Give an expression, or parts of it, a name.

1. Check short-circuiting. In `a() || b()`, moving both calls into variables makes `b()` always run. That may be slow, cause side effects, or fail when `a()` was guarding it. Leave guarded parts in place, or use Extract Method for them so they stay lazy.
2. Declare a variable just before the expression and assign one part to it. Name it for its meaning, such as `isEligibleForRefund`. Make it constant where the language allows.
3. Replace that part with the variable, and run the tests.
4. Repeat for the other complex parts.

If the same expression appears in other methods, use Extract Method. Opposite: Inline Temp.

## Inline Temp

Replace a variable with the expression assigned to it. This gains little by itself. It is mainly a step toward Replace Temp with Query or Extract Method.

1. Check that the variable is assigned once, and that nothing it reads changes before its last use.
2. Check that it is not caching something expensive or something with side effects. If it is, keep it.
3. Replace each use with the expression, adding parentheses where precedence needs them.
4. Delete the declaration, and run the tests.

Keep the variable if its name explains something the expression does not.

## Replace Temp with Query

Move the expression behind a variable into a method, and call the method where the variable was used.

1. Check that the variable is assigned exactly once. If not, use Split Temporary Variable first.
2. Check that the expression changes no state. If it does, separate the part that reads from the part that writes first.
3. Check that the inputs do not change between uses. The variable kept the original value; the query will compute a new one.
4. Use Extract Method to turn the expression into a method that only returns a value.
5. Replace the variable with calls to it, and run the tests.

An extra method call rarely matters for speed. If the computation is expensive or runs in a hot loop, extract the method and keep the variable to hold its result.

## Split Temporary Variable

Give each value its own variable. Loop counters and variables that accumulate a result, such as a running total, have one job already. Leave them alone.

1. At the first assignment, rename the variable for the value it holds there.
2. Rename the uses up to the next assignment.
3. At the next assignment, declare a new variable with its own name. Repeat to the end of the method.
4. Make each one constant where the language allows, so the compiler finds any use you missed. Run the tests.

If the assignments happen in different branches and are read after they join, they are one value. Do not split them.

## Remove Assignments to Parameters

Use a local variable in place of a reassigned parameter.

1. Check how the language passes arguments. If the parameter is passed by reference, such as `ref` in C# or `&` in C++ and PHP, callers may rely on the assignment. In that case it is an output, and removing it changes behavior.
2. Declare a local variable set to the parameter's value, named for what it will hold.
3. Use the local variable in all the code after it, and run the tests.

This covers reassigning the parameter itself. Changing the contents of an object that was passed in is a side effect callers may depend on. Leave that as it is and mention it to the user.

A default value (`x = x ?? 10`) can move to the parameter list if the language's defaults treat null and missing values the same way your code does. In JavaScript they do not: a default parameter applies to `undefined` but not to `null`.

## Replace Method with Method Object

Turn the method into a class whose fields are the method's local variables, so that parts can be extracted without passing everything around. It adds a class, so try the other techniques first.

1. Create a class named for what the method does.
2. Add a field for the original object, if the method uses its data or methods.
3. Add a field for each parameter and each local variable.
4. Add a constructor that takes the original object and the parameters.
5. Add a main method, such as `compute()`, and copy the original body into it, using the fields in place of the locals.
6. Replace the original body with code that creates the object and calls its main method. Run the tests.
7. Extract methods inside the new class, one at a time.

Create a new object for each call. Reusing one leaks values between calls.

In a language with closures or modules, a module with a small state object can do the same job. Use whichever fits the codebase.

## Substitute Algorithm

Replace the body of a method with a different algorithm, for example because a simpler one exists, a library already provides it, or the requirements have moved too far for the old one.

1. Simplify the existing method first, extracting anything that is not part of the algorithm.
2. Make sure the tests cover edge cases: empty input, one item, duplicates, ties and ordering, limits, and errors.
3. Write the new algorithm as a separate method next to the old one.
4. Run both on the same inputs and compare the results. When they differ, find out which one is wrong. It is usually the new one. If the old one has a bug, tell the user and let them decide, because fixing it changes behavior.
5. Switch callers to the new method, run the tests, and delete the old one.

If the change is meant to improve speed, measure before and after.

## Report

Tell the user which techniques you applied and where, the test results before and after, and anything you left alone on purpose, such as a variable kept because it caches an expensive call. List any existing behavior that looks like a bug. Do not fix it as part of the refactor.

## Source

Based on [Composing Methods](https://refactoring.guru/refactoring/techniques/composing-methods) from Refactoring.Guru.
