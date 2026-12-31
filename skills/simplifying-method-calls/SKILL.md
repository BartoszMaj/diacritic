---
name: simplifying-method-calls
description: Make methods and functions easier to call and understand by improving their names, parameters, return values, visibility, and error handling without changing what the program does. Covers renaming, adding, removing, and grouping parameters, splitting boolean-flag methods, separating queries from side effects, removing setters, hiding internals, factory methods, and choosing between error codes, exceptions, and checks. Use whenever the user wants to rename a method or function, change a signature, shorten a parameter list, get rid of a flag argument, clean up an API or interface, stop a getter from changing state, make an object immutable, or replace error codes or try/catch used for normal flow, even if they do not name the technique.
---

# Simplifying method calls

A method's signature is what the rest of the program sees. These fourteen techniques make it say what the method does, ask only for what it needs, and hide the rest.

Changing a signature affects every caller. Before starting, have passing tests that cover the method and its callers, or write some that capture what they do now. Change one thing at a time and run the tests after each. If the `refactoring` skill is available, follow it for the overall process. If it is unclear what is wrong, start with `code-smells`.

"Method" here includes functions, constructors, hooks, and component props.

## Choose a technique

Steps for each are in [references/techniques.md](references/techniques.md). Read the entry before applying one.

| What you see | Use |
|---|---|
| A name that does not say what the method does | Rename Method |
| A method that needs data it cannot reach | Add Parameter |
| A parameter the method does not use | Remove Parameter |
| A method that returns a value and also changes something | Separate Query from Modifier |
| Several methods that differ only in a value inside them | Parameterize Method |
| A flag or option that selects between different behaviors | Replace Parameter with Explicit Methods |
| Several values taken from one object and passed separately | Preserve Whole Object |
| An argument the method could get for itself | Replace Parameter with Method Call |
| The same group of parameters in several methods | Introduce Parameter Object |
| A setter for something that should not change after creation | Remove Setting Method |
| A public method that nothing outside uses | Hide Method |
| A constructor that has to choose, reuse, or prepare something | Replace Constructor with Factory Method |
| A special return value, such as `-1` or `"EMPTY"`, that means failure or nothing found | Replace Error Code with Exception, which also covers when a null or result value fits better |
| An exception used for a case that could be checked first | Replace Exception with Test |

### Order for a signature with several problems

1. Remove parameters that are not used.
2. Split flags into separate methods, and queries from modifiers. This often shows what the method should be called.
3. Shorten what is left: pass the whole object, let the method get the value, or group the parameters.
4. Replace error codes. If a flag decides which codes can come back, do this together with splitting the flag.
5. Rename last, when it is clear what the method does.

If callers outside your reach are affected, plan the final signature first and change it once.

## Change a signature safely

Most of these techniques use the same steps:

1. Find every declaration: superclasses, subclasses, interfaces, mocks, and test doubles. They all have to change together.
2. Find every caller. See the checks below for the ones a search can miss.
3. Create the new method, and make the old one call it.
4. Move callers over in small groups. Run the tests after each.
5. Delete the old method when nothing calls it. If it is public and you cannot see every caller, keep it, mark it as deprecated, and say what to use instead.

If all callers are in the repository and a reliable rename tool or a type checker covers them, one change is fine.

## Checks that apply to every technique

- **Callers a search can miss:** reflection, dependency injection, routes, templates, event handlers, serializers, configuration, dynamic calls such as `obj[name]()`, and strings that contain the name.
- **Methods passed as values:** `list.map(parse)` passes extra arguments. Adding a second parameter to `parse` changes what it receives.
- **Overrides:** renaming only the parent or only the child breaks the link between them without an error in many languages. A method you add may also collide with one a subclass already has. If a subclass changes only one of several methods you are merging, callers must still reach its version.
- **Argument order:** if two parameters have the same type, swapping them still compiles. Check each call, and prefer named arguments or an object when the order is not obvious.
- **When arguments are evaluated:** moving a call from the caller into the method changes when it runs, how often, and whether it runs at all if the method returns early.
- **Defaults:** a missing argument, `null`, and an explicit default can behave differently. Keep each one's current result.
- **Names used outside the code:** keyword argument names, JSON fields, command-line flags, and API parameters are part of the interface in many languages and frameworks.
- **Errors callers rely on:** find who catches the exception, checks the code, or matches the message text.

If a change would break an outside caller and you cannot ask the user, keep the old signature working and report it.

## Report

Tell the user the old and new form of each signature that changed, which old forms still work and when they could go, and the test results before and after. List anything you left alone on purpose, callers that you could not check, and any existing behavior that looks like a bug. Do not fix bugs as part of the refactor.

## Source

Based on [Simplifying Method Calls](https://refactoring.guru/refactoring/techniques/simplifying-method-calls) from Refactoring.Guru.
