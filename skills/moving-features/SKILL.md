---
name: moving-features
description: Move behavior and data to the class or module where they belong without changing what the program does, using Move Method, Move Field, Extract Class, Inline Class, Hide Delegate, Remove Middle Man, Introduce Foreign Method, and Introduce Local Extension. Use whenever the user wants to split a class or module that does too much, move a method, function, or field somewhere else, merge or remove a class that does too little, fix responsibilities that sit in the wrong place, reduce coupling or call chains between objects, remove a pass-through wrapper, or add a missing method to a library class they cannot edit, even if they do not name the technique.
---

# Moving features between objects

Code is easier to change when behavior sits with the data it uses and each class has one responsibility. These eight techniques move code between classes to get there.

Each technique preserves behavior. Before starting, have passing tests that cover the affected classes and their callers, or write some that capture what they do now. Move one method or field at a time and run the tests after each. If the `refactoring` skill is available, follow it for the overall process. If it is unclear what is wrong, start with `code-smells`. If a long method mixes the concerns of several classes, split it with `composing-methods` before moving the parts.

"Class" here includes modules, components, and hooks. In code that is not object-oriented, move functions between modules, and do not introduce classes the codebase would not otherwise use.

## Choose a technique

| What you see | Use |
|---|---|
| A method that uses another class more than its own | [Move Method](#move-method) |
| A field that another class uses more than its own | [Move Field](#move-field) |
| One class doing the work of two | [Extract Class](#extract-class) |
| A class that does almost nothing, with no plans for more | [Inline Class](#inline-class) |
| Callers that go through one object to reach another | [Hide Delegate](#hide-delegate) |
| A class that mostly forwards calls | [Remove Middle Man](#remove-middle-man) |
| A library class you cannot edit that lacks one or two methods | [Introduce Foreign Method](#introduce-foreign-method) |
| A library class you cannot edit that lacks several | [Introduce Local Extension](#introduce-local-extension) |

To decide where something belongs, look at what it uses and what it changes with. Put a field with the methods that use it most. What it changes with matters more than what it reads: a shipping price rule may read only the address, but it changes with pricing, so it stays with pricing. If the evidence is even, leave the code where it is.

Three pairs undo each other: Extract Class and Inline Class, Hide Delegate and Remove Middle Man, and moving a method there and back. If you are about to reverse a recent change, check the history for the reason it was made.

## Checks that apply to every technique

Moving a member changes how the rest of the program reaches it. Before moving one, check:

- **Callers:** find all of them, including tests, templates, reflection, dependency injection, configuration, and strings that contain the name. If the member is part of a public API or you cannot see every caller, keep the old name working and have it delegate to the new one. A class that keeps forwarding methods for this reason is acceptable. Tell the user which ones could go once outside callers have moved.
- **Look-alike objects:** in dynamically or structurally typed code, callers may pass plain objects or test doubles. A new method that the code now expects will be missing on them.
- **Inheritance:** is it declared or overridden in a superclass, subclass, or interface? Moving one version breaks the dispatch between them. Check the calls it makes too: if it calls a method that a subclass overrides, the moved version must still reach the override.
- **Stored and transmitted shape:** is the object serialized, mapped to a database, cached, logged, or compared by its fields? Moving a field can change the output without failing a unit test. Keep the outside shape the same with a mapping or a custom serializer. In JavaScript, matching the JSON is not enough if callers spread the object, list its keys, or compare it deeply, because getters on the prototype and private fields are invisible to all three. If that is not possible, stop and ask the user, because it needs a data migration. If you cannot ask, leave the field where it is and report it.
- **Lifetime and sharing:** will the new owner exist whenever the value is needed? If several objects share the new owner, a value that was separate for each one becomes common to all.
- **Null handling:** the old object may have worked when the other one was missing. Keep that behavior.
- **Dependencies:** does the move create an import cycle, or make a low-level module depend on a higher-level one?
- **Locks, transactions, and access checks:** does the current location provide one that the new location would skip?

## Move Method

1. List everything the method uses in its current class. Move along anything that only it uses. If other methods share those things, consider moving the group together.
2. Check for declarations in superclasses, subclasses, and interfaces. If there are any, leave the method where it is unless the target can offer the same polymorphism.
3. Create the method in the target class. Give it a name that fits there: `Order.customerLabel()` might become `Customer.label()`.
4. If it still needs its old object, pass the specific values it needs. Pass the whole object only if it needs many of them. Needing a lot from the old object suggests the method should stay.
5. Decide how the old class reaches the target: an existing field, a parameter, or a new field.
6. Turn the old method into a one-line call to the new one, and run the tests.
7. Change callers to use the new method directly, then delete the old one. Keep the delegating version if callers outside your reach depend on it.

## Move Field

1. If the field is public, encapsulate it first, so that all access goes through accessors you control.
2. Create the field and its accessors in the target class.
3. Decide how the old class reaches the target.
4. Point the old accessors at the new field, and run the tests. Include any superclass and subclasses that used the field directly.
5. Delete the old field. Do not leave two copies, because they will drift apart.
6. Change callers to use the target directly where that is clearer. Remove the old accessors if nothing needs them.

## Extract Class

1. Write down the responsibility that is leaving, in one sentence. If you need "and" to describe it, choose a smaller part. Fields that change together, or that only some methods use, are good candidates.
2. Create the new class, named for that responsibility.
3. Link the old class to the new one. Keep the link one-way so the new class can be used without the old one.
4. Move the fields with Move Field, then the methods with Move Method. Move private helper methods before the methods that call them. Fields that always change together can move as one step. Run the tests after each step.
5. Review both classes. Rename the old one if its name no longer fits, and look for a two-way link that crept in.
6. Decide how much to expose. If changing the new object directly could put the old class in an invalid state, keep it private or make it immutable. Otherwise callers can use it directly.

Do not extract a class that would have only one trivial method or no behavior, unless the type itself adds meaning, such as `Money` or `EmailAddress`.

Opposite: Inline Class.

## Inline Class

1. Check that the class is not there for a reason that is hard to see: a test seam, a framework requirement, a boundary around a third-party library, or a type that prevents mix-ups.
2. Choose the class that will absorb it, usually its main or only user. If it has several unrelated users, inlining would duplicate it, so leave it.
3. In the receiving class, create methods that match the public ones and delegate to the old class.
4. Change all references to use the receiving class, and run the tests.
5. Move the fields and methods across one at a time until the old class is empty, then delete it.

Opposite: Extract Class.

## Hide Delegate

Callers use `order.customer.address.city`, so they depend on how those objects are connected.

1. For each thing callers need from the hidden object, add a method on the object they already hold. Name it for what the caller wants, such as `order.shippingCity()`.
2. Change callers to use it, and run the tests.
3. Remove the accessor for the hidden object if nothing uses it anymore.

Add only the methods that callers need now. If you find yourself copying most of the hidden object's interface, let callers use it directly. If callers do something with the value, consider moving that behavior too.

Opposite: Remove Middle Man.

## Remove Middle Man

1. Read every forwarding method and confirm that it only forwards. Watch for access checks, logging, caching, null handling, argument defaults, and error translation. Keep the methods that do any of these.
2. Check that the class is not a deliberate Proxy, Decorator, Adapter, or boundary around a third-party library.
3. Add an accessor for the object behind it, or give callers that object directly.
4. Change callers to call the object, one forwarding method at a time. Run the tests after each.
5. Delete each forwarding method when nothing calls it. If nothing is left, delete the class. If the class is exported or public, finding no callers in the repository does not mean there are none. Leave it in place and tell the user what to check before removing it.

It is fine to stop partway: keep the forwarding methods that are used often, and remove the rest.

Opposite: Hide Delegate.

## Introduce Foreign Method

1. Check whether the installed version, or a newer one, already has what you need.
2. Create a function in your own code that takes the library object as a parameter.
3. Move the logic into it, and replace the repeated fragments with calls to it. Run the tests.
4. Add a comment saying that it belongs on the library class and is here because that class cannot be edited.

If the language has extension methods, as C#, Kotlin, and Swift do, use one. Do not modify a library's class at runtime (monkey-patching) unless the codebase already does so, because it affects all other code that uses the class.

If several classes need the function, or you have more than two, use Introduce Local Extension.

## Introduce Local Extension

1. Choose the form:
   - **Subclass:** less code. It works only if the class can be extended and you control where its instances are created.
   - **Wrapper:** works for any class. It holds the original object and forwards the methods you need.
2. Give it a way to be created from an existing instance of the original, plus the original's usual constructor arguments if callers create new ones.
3. Add the new methods. Move in any foreign methods that already exist for this class.
4. Use the extension where the new behavior is needed, and run the tests. Other code can keep using the original.

With a wrapper, check the places where it meets the original type. Equality, type checks, and serialization will treat the two as different, and library functions may need the original object. Provide a way to get it back. With a subclass, methods inherited from the library may return the original type.

## Report

Tell the user what moved and where it went, which old names still work and why, and the test results before and after. List anything you left in place on purpose, any risk to stored data or outside callers, and any existing behavior that looks like a bug. Do not fix bugs as part of the move.

## Source

Based on [Moving Features between Objects](https://refactoring.guru/refactoring/techniques/moving-features-between-objects) from Refactoring.Guru.
