# Simplifying method calls: techniques

"Change the signature" below means the steps in "Change a signature safely" in [SKILL.md](../SKILL.md). Run the tests after each step that changes working code.

## Contents

- **Names and visibility:** [Rename Method](#rename-method), [Hide Method](#hide-method), [Remove Setting Method](#remove-setting-method)
- **Parameters:** [Add Parameter](#add-parameter), [Remove Parameter](#remove-parameter), [Preserve Whole Object](#preserve-whole-object), [Replace Parameter with Method Call](#replace-parameter-with-method-call), [Introduce Parameter Object](#introduce-parameter-object)
- **What a method does:** [Separate Query from Modifier](#separate-query-from-modifier), [Parameterize Method](#parameterize-method), [Replace Parameter with Explicit Methods](#replace-parameter-with-explicit-methods), [Replace Constructor with Factory Method](#replace-constructor-with-factory-method)
- **Errors:** [Replace Error Code with Exception](#replace-error-code-with-exception), [Replace Exception with Test](#replace-exception-with-test)

## Rename Method

1. Write one sentence that says what the method does, including side effects. Use its main verb and noun as the name: `createOrder`, `renderInvoice`.
2. If the sentence needs "and", the method may do two things. Consider splitting it before renaming.
3. Use the words the codebase already uses for the same idea, such as `fetch` or `load`.
4. Change the signature.
5. Update comments, documentation, log messages, and tests that mention the old name. Leave names that other systems depend on, such as metric names and log text that is searched or alerted on, and tell the user.

## Hide Method

1. Confirm that nothing outside the class uses the method. Include tests, frameworks, templates, and subclasses. If it is part of a published package, treat it as used.
2. Give it the narrowest visibility that works: private, or protected if subclasses need it.
3. If only tests call it, test it through the public methods that use it. If that is not practical, leave it visible and report it.

In languages without enforced visibility, use the codebase's convention, such as a leading underscore or leaving it out of the module's exports. JavaScript `#private` members cannot be reached by subclasses, proxies, or code outside the class, so moving to them is stricter than a convention.

## Remove Setting Method

Use this when a value should be fixed once the object exists.

1. Find every call to the setter, and every direct assignment.
2. Continue only if all of them happen while the object is being created. If one happens later, the value does change. Leave the setter, or give the change a meaningful method such as `reschedule(date)`.
3. Add a constructor parameter for the value if there is none, and move the values from the setter calls into the constructor calls.
4. If the setter validates or converts the value, keep that in the constructor.
5. Delete the setter, and make the field read-only where the language allows.

Check for frameworks that fill objects through setters, such as ORMs, form binding, and deserializers.

## Add Parameter

1. Look for a better source first: the object may already have the data, an existing parameter may lead to it, or it may belong in the object as a field. A growing parameter list is a smell of its own.
2. Choose a default for existing callers that gives exactly the current behavior. If no value does, update every caller and make the parameter required.
3. Put it at the end, unless the codebase has another convention.
4. Change the signature.

Avoid adding a boolean that switches behavior. Write a second method.

Opposite: Remove Parameter.

## Remove Parameter

1. Check that no version of the method uses it, including overrides, interface implementations, `arguments`, and variadic access.
2. Check whether the signature is fixed by something else: a callback, an event handler, a framework hook, or an interface. If so, keep the parameter and mark it as unused in the way the language does.
3. Look at what callers pass. If producing the argument has a side effect, or can throw, keep that call as its own statement or ask the user.
4. Change the signature. Removing a parameter from the middle shifts the ones after it, so check every call by position.
5. Remove code in the callers that only existed to produce the argument.

Opposite: Add Parameter.

## Preserve Whole Object

1. Check that the values really come from the same object at every call. If some callers have only the values, keep the parameters.
2. Check the dependency. The method will now know about the object's type. If it lives in a lower-level or shared module, keep passing values.
3. Add a parameter for the object.
4. Replace the old parameters one at a time with reads from the object inside the method.
5. Remove the old parameters, then the code in callers that extracted the values.

Check for callers that changed a value before passing it, such as a trimmed name or a converted amount. The method would now see the original. If the object can change while the method runs, as in asynchronous code, the method will also see that change.

If the method uses mostly the object's data, consider moving it there.

## Replace Parameter with Method Call

1. Check that the method can make the same call and get the same answer. The call must not depend on something only the caller has, and nothing may change the answer between the two points.
2. Check that every caller passes this same value. If one passes something else, such as a test or an override, the parameter is doing useful work.
3. Check for side effects and cost. The call may now run more often, or not at all.
4. If getting the value takes more than one simple call, extract it into its own method first.
5. Replace uses of the parameter with the call, then remove the parameter.

Keep the parameter if it lets tests or callers supply a value such as the current time, or if removing it would add a dependency on something global.

## Introduce Parameter Object

1. Check that the values belong together. Remove one, and see whether the rest still make sense without it. If they do, this is only a way to hide a long list.
2. Look for an existing type that already fits.
3. Create an immutable type, named for the concept: `DateRange`, not `ReportParams`.
4. Add it as a parameter, and have callers build it from the values they pass now.
5. Replace the old parameters one at a time with reads from the object, then remove them.
6. Move behavior for the group into the type, such as `range.includes(date)`. Then use the type in the other methods that take the same group.

Keep the current defaults for missing values. Validation in the new type is a behavior change if bad combinations were accepted before.

An options object is a different tool: a plain object that gives names to several optional settings. It is fine for that, and needs no class.

## Separate Query from Modifier

1. List what the method returns and what it changes. Changes that nobody can observe, such as filling a private cache, do not count.
2. Create a query that returns the value and changes nothing.
3. Work out whether the original returns the value from before or after the change. This decides the order in which callers make the two calls.
4. Change the original to use the query for its return value. Run the tests.
5. At each call that uses the value, call the query and the modifier separately, in the right order. If the call was in a condition or a loop, make sure that the modifier still runs exactly as often. A caller that called the original twice caused the change twice. Keep both, and report it if it looks like a mistake.
6. Remove the return value from the original, and rename it if the name describes the query.

Keep them together when separating them would be wrong:

- The two must be atomic: `pop`, `getAndIncrement`, taking a lock, claiming a job, or a database `UPDATE ... RETURNING`. Two calls would let something else run in between.
- The result describes the change, such as the number of rows deleted or the identifier created.

In those cases, choose a name that shows the change, such as `takeNext`.

## Parameterize Method

1. Compare the methods line by line, including overrides in subclasses. Confirm that they differ only in values, and not in order, rounding, or error handling.
2. Create one method with a parameter for the value that differs, named for what it means.
3. Make each old method call it with its value. Run the tests.
4. Decide whether the old methods should stay. A name such as `applyHolidayDiscount()` may say more than `applyDiscount(0.15)`. Remove the ones that add nothing. If they all stay, make the shared method private.

Stop if the parameter would select between blocks of code. That is a flag, and the methods should stay separate.

Opposite: Replace Parameter with Explicit Methods.

## Replace Parameter with Explicit Methods

1. List the values of the parameter and what each one does. Include what happens for null and unknown values.
2. Create a method for each value, named for what it does: `archive()` and `delete()`, not `remove(true)` and `remove(false)`.
3. Extract the code that they share into a private method.
4. Make the original call the new methods. Run the tests.
5. Move callers that pass a fixed value to the matching method.
6. If one or two callers pass a variable, a small conditional in each is fine. If many do, keep the original for them.
7. Delete the original when nothing calls it.

Leave the parameter if each value only changes a small detail, or if there are many values and more arrive often.

Opposite: Parameterize Method.

## Replace Constructor with Factory Method

Use this when creating the object involves choosing a subclass, returning an existing instance, doing asynchronous work, or telling apart several ways to create it.

1. Create a factory method, named for the way it creates the object: `Money.fromCents(500)`, `User.guest()`.
2. Make it call the constructor. Move direct constructor calls to the factory.
3. Move work that is not about setting up fields, such as lookups and choices, from the constructor into the factory.
4. Make the constructor private, if nothing else needs it.

Before making it private, check subclasses, ORMs, deserializers, dependency injection, and tests. If the factory returns shared instances, callers that change the object or compare by identity will be affected.

A constructor that only sets fields needs no factory.

## Replace Error Code with Exception

1. Decide what the value means, from how callers treat it:
   - **Nothing found:** return null or an optional value. If the old value reaches a public result, convert it back there.
   - **An expected outcome that most callers handle on the spot,** such as not enough stock: a result value or a check that callers make first may read better than an exception.
   - **A failure that callers usually pass on:** use an exception, and continue with the steps below.
2. Check what the codebase does. If it uses result types, or the language does by convention, as in Go and Rust, stay with that.
3. Choose or create an exception type that callers can catch by itself. Include the details the code carried.
4. Find every caller, and note which ones check the code and which ignore it. A caller that ignored a failure will now stop. To keep the behavior, catch the exception there and continue, and report it to the user.
5. Create a new method that throws. Make the old one catch the exception and return the code. Run the tests.
6. Move callers over one at a time: the success path in `try`, and the old error branch in `catch`. Catch only the new type.
7. Delete the old method when nothing calls it.

Check that throwing does not skip cleanup, leave a transaction open, or escape from a callback, an event handler, or a promise that nobody awaits. Keep the codes at the boundary if they go to another system.

## Replace Exception with Test

Use this when an exception handles a normal, predictable case, such as an empty list.

1. Work out exactly which conditions cause the exception, including the less obvious ones. Go through each expression in the `try` block and ask what it does with an empty, missing, or wrongly typed value.
2. Write a check for those conditions before the call, and move the code from the `catch` block into it.
3. Make the `catch` block fail loudly for now, and run the tests. If it is reached, the check has missed a case.
4. Remove the `try`/`catch`. If it also caught other errors, those will now reach the caller. Keep handling for the ones that can still happen.

Keep the exception when the check cannot be reliable: a file can be deleted between the check and the read, and another request can take the last seat. The same applies when checking costs as much as doing the work, as in parsing. Python code often prefers trying first, so follow the codebase.

Replace Error Code with Exception covers the reverse case, where a return value hides a real failure.
