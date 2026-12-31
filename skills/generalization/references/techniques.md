# Generalization: techniques

Run the tests after each step that changes working code. The checks in `SKILL.md` apply to every technique here.

## Contents

- **Moving up:** [Pull Up Field](#pull-up-field), [Pull Up Method](#pull-up-method), [Pull Up Constructor Body](#pull-up-constructor-body)
- **Moving down:** [Push Down Method](#push-down-method), [Push Down Field](#push-down-field)
- **Adding and removing levels:** [Extract Subclass](#extract-subclass), [Extract Superclass](#extract-superclass), [Extract Interface](#extract-interface), [Collapse Hierarchy](#collapse-hierarchy)
- **Sharing an algorithm:** [Form Template Method](#form-template-method)
- **Inheritance and delegation:** [Replace Inheritance with Delegation](#replace-inheritance-with-delegation), [Replace Delegation with Inheritance](#replace-delegation-with-inheritance)

## Pull Up Field

1. Check that the field means the same thing in each subclass: type, unit, default, whether it can be null, and when it is set. Check that every subclass has it. If some do not, leave the field where it is, or add a level between for those that do.
2. If the names differ, rename them to one name. Keep the old name in serialized output and in public access.
3. Declare the field in the parent with the narrowest visibility the subclasses can use.
4. Remove every subclass declaration in the same step. A declaration that stays behind creates a second field in Java and C#, and resets the value in JavaScript.
5. Compare the order of keys if the object is serialized, listed, or hashed. If it changed and something depends on it, keep the assignment in the subclass constructors. In JavaScript, Python, and Ruby, a field that is only assigned needs no declaration, so methods in the parent can already use it.

If subclasses start with different values, pass the value to the parent's constructor.

Opposite: Push Down Field.

## Pull Up Method

1. Compare the method in every subclass line by line, including rounding, null handling, error messages, and the constants and helpers it uses. The same text can still do different things if a helper or constant differs by class.
2. Make the versions identical, one small change at a time. If the results differ for any input, stop: pull up only the shared part, or use Form Template Method.
3. Deal with what the method uses. Pull up fields and helpers that are the same. For those that differ, declare an abstract method or getter in the parent. Do this only if every subclass can provide it.
4. If the method calls `super`, check what that reaches from the parent. If the parent already has a method with this name, find who inherits it before replacing it.
5. Copy the method to the parent. Delete it from one subclass at a time, and run the tests after each.
6. Change callers to accept the parent type where they need only the shared part. With overloaded methods, a wider type can select a different overload.

If one subclass needs a different version, let it keep its override. If only some of the subclasses share it, use a function, or a level between: see [Extract Superclass](#extract-superclass).

Opposite: Push Down Method.

## Pull Up Constructor Body

1. Find the statements every subclass constructor runs with the same meaning. Only the ones at the start can move, because the parent's constructor runs first.
2. Move shared statements to the start if nothing before them affects them. Validation is part of this: moving an assignment past a check changes which error is thrown, and what has happened by then.
3. Create or extend the parent constructor. It takes only the values it uses. If other code creates the parent or subclasses it, keep the old signature working.
4. Replace the shared statements in each subclass with a call to the parent constructor, as the first statement. Pass the arguments in the right order. If the parent already had a constructor, check that it still runs exactly once.
5. If the shared code calls a method that a subclass overrides, do not move it. The method would run before the subclass's fields are set.
6. If shared code cannot move to the start, because of its place in the middle, the order of errors, or the order of keys, put it in a parent method that each constructor calls at the original point. Choose a name that no subclass uses. Final fields in Java and similar languages cannot be set this way.

Where subclasses inherit constructors, as in Python, Ruby, and JavaScript, delete a subclass constructor that only passes its arguments on.

## Push Down Method

1. Find every caller, including those that hold the parent type. If a caller calls the method on any object of the parent type, the method belongs to the parent. Leave it.
2. Find which subclasses use it, including through other inherited methods and `super`. If the parent is created directly, check whether those objects need it.
3. If one subclass uses it, copy it there. If several do, avoid copies: add a level between, or move the logic to a function they share.
4. Remove it from the parent. Raise the visibility of anything it uses only if necessary.
5. Check every remaining subclass for calls that now fail. In dynamic languages, search for the name as a string too.

If the inherited version does nothing or throws "not supported", callers may rely on that. Removing it turns a quiet result into an error, or one error into another.

Opposite: Pull Up Method.

## Push Down Field

1. Push down the methods that use the field first.
2. Check that nothing reads it from the parent type or from the other subclasses, including serializers, queries, templates, and reports. A field that was always present with a default value will now be missing.
3. Declare it in each subclass that needs it, with the same starting value, set at the same moment.
4. Remove it from the parent and from the parent's constructor.

Pushing a field into several subclasses creates duplicates. Do it only if they will use the field differently. Otherwise, add a level between. If the class maps to a database table, a pushed-down field may need a migration.

Opposite: Pull Up Field.

## Extract Subclass

Use this when some objects of a class have extra features, and an object never gains or loses them. If it can, or the class varies in a second way, use a separate object: `moving-features` has Extract Class, and `organizing-data` has Replace Type Code with State/Strategy, if available.

1. Create the subclass. If the features need extra data, give it a constructor that takes that data and calls the parent's.
2. Find every place that creates the object, including deserializers, ORMs, copy methods, and tests. Use the subclass where the features apply. If the choice depends on data, make it in one factory.
3. Push down the methods for the special case, then the fields.
4. Find the flag that selected the behavior, such as `isElectric`. Replace the conditionals on it with overridden methods. Remove the flag when nothing reads it. If it is public or stored, keep it as a getter that returns a constant, and make sure the serializer still includes it.
5. Look for code that sets the flag after the object is created. If there is any, the object changes kind, and a subclass is the wrong choice.

If the parent is still created directly, keep it concrete.

Opposite: Collapse Hierarchy.

## Extract Superclass

1. Confirm that the classes are the same kind of thing, and that some caller can use the shared type. If they only share code, use a function or an object they hold.
2. Check whether either class already has a parent. If both have the same one, insert the new class between, and keep calling the old parent's constructor. If the parents differ and the language allows only one, use a held object, a trait, or an interface.
3. Create an empty parent, named for what the classes have in common. Make it abstract if nothing should create it. Make both classes extend it. In JavaScript, each constructor must now call `super()` before it uses `this`.
4. Move the shared members with Pull Up Field, then Pull Up Method, then Pull Up Constructor Body.
5. Look at the methods left behind. Similar ones may need Extract Method or Form Template Method.
6. Change callers to accept the parent where that is enough.

**A level between:** when only some subclasses share members, create a class that extends the current parent, and make those subclasses extend it. Then continue from step 4. Constructor calls still pass through every level. Keep the new class private to its module if nothing outside needs it.

Opposite: Collapse Hierarchy.

## Extract Interface

1. List the methods that one group of callers uses. That list is the interface. Keep it small.
2. Name it for the role: `Billable`, not `EmployeeInterface`.
3. Check that each class means the same thing by those methods: units, errors, null results, and side effects. A type checker compares only the signatures.
4. Declare the interface, then have the classes implement it. In TypeScript, Go, and Python with `Protocol`, matching the shape is enough.
5. Change parameter and variable types in callers to the interface.

In a language without interfaces, a short comment or a shared test that runs against every class records the contract. This technique shares no code. To remove duplication, use Extract Superclass or a held object. For one class with one kind of caller, an interface adds nothing unless it marks a boundary the codebase wants.

## Collapse Hierarchy

1. Check that the class is not there for a hidden reason: a type check, a `catch` clause, a stored class name, an ORM type, a framework registration, or a marker with no members.
2. Choose which class stays. Prefer the one that outside code names. If the parent has other subclasses, keep the parent: removing it would make them inherit from a sibling they are not a kind of.
3. Compare the methods that both define. If the subclass overrides one, objects of the parent and of the subclass behave differently today. If both kinds are created, stop, or keep the difference as a constructor value.
4. Move the members with Pull Up, or Push Down if the parent is going. Join an override and the `super` method it calls into one method, in the same order.
5. Replace each use of the removed class: creation, types, imports, type checks, and comments. If only objects of the removed class passed a type check, replace it with a field.
6. Delete the class. If the name is public or stored, keep it as an alias for the remaining class, and check that `constructor.name` or its equivalent does not reach stored data.

Opposite: Extract Subclass, Extract Superclass.

## Form Template Method

When only one or two steps differ and they need no state, pass them as values or functions: `exportRows(rows, { formatRow, footer })`. This does the same job without a hierarchy. Use the steps below when several steps differ or they use the object's state.

1. Write the steps of each version side by side. Continue only if the order is the same. If one version skips a step, that step can be a hook with an empty default.
2. Split each version into methods, one for each step. Use the same names and signatures in every class. If `composing-methods` is available, it has the details of extracting safely.
3. Pull up the steps that are identical.
4. Declare the steps that differ in the parent. Make them abstract, or give them a default if outside code may subclass the parent.
5. When the main method reads the same in every subclass, pull it up. If a sibling does not have this method, pulling it up gives it one, and code that checks for the method will start to include that sibling. Use a level between.
6. Check that no step name was already used for something else in a subclass, because the parent will now call it.

Steps usually run in a fixed order for a reason, so prevent overriding of the main method if the language can.

If `design-patterns` is available, it has Ruby and TypeScript examples under Template Method.

## Replace Inheritance with Delegation

If the parent is a thin layer over a list, a map, or a few fields, the class can hold that data directly and define the few methods it needs. This avoids a nested object in stored data. Steps 1, 2, 6, and 7 still apply.

1. List what the subclass inherits, and mark what callers use, what its own methods use, and what the parent calls on itself.
2. Look at the last group. If the parent's `addAll()` calls `this.add()`, and the subclass overrides `add()`, the override runs today. After the change, the parent object calls its own `add()`, and the subclass's version is skipped. For each case, reimplement the calling method in the class, or pass the override in as a callback. If neither is reasonable, keep the inheritance.
3. Add a field for the parent object, created with the arguments that went to `super`, at the same point in the constructor. Create one for each object. A shared one would mix their state.
4. Change `super.x()` and inherited calls to go through the field, one method at a time. If the parent holds state, move all methods that use the same state in one step, because the two copies would drift apart.
5. Add a forwarding method for each inherited member that callers use, including getters, setters, static members, iteration, `toString`, and equality.
6. Remove the inheritance. Search for type checks, parameters typed as the parent, and collections of the parent. Give both classes a shared interface if callers need one.
7. Check where the object itself is visible. A parent method that returned `this` for chaining, or that registered `this` as a listener, now uses the inner object. Return the wrapper from the forwarding method. Equality, map keys, and serialized output also see two objects.

Some descriptions of this technique first set the field to `this`, as a halfway step. Avoid it for overridden methods: `this.inner.add()` would call the override again and never end.

Members you do not forward are no longer available. If the class is exported, tell the user which ones.

Opposite: Replace Delegation with Inheritance.

## Replace Delegation with Inheritance

This gives up flexibility, so use it only if all of these are true:

- The class forwards every public method of the object, and really is a kind of it.
- It has no other parent.
- The object is not shared, replaced later, passed in from outside, or null.
- The other class is meant to be subclassed, and you control it or its internals are stable.

1. Compare each forwarding method with its target. Keep the ones that log, cache, check access, change arguments, or translate errors. They become overrides that call `super`.
2. Check for private or internal methods with the same name in both classes. They would become overrides.
3. Make the class extend the other one, and pass the constructor arguments to `super`.
4. Remove the pure forwarding methods one at a time, and change uses of the field to `this` or `super`. If names differ, rename to match, and keep the old name if callers use it. If you point the field at `this` as a halfway step, delete each forwarding method in the same step, or it will call itself forever.
5. Remove the field.
6. Look for methods on the parent that call its other methods. They now reach your overrides, and a log or check that ran once may run twice.

If only the amount of forwarding code is the problem, use the language's support for delegation, such as Kotlin's `by`, or Ruby's `Forwardable`. If callers can use the inner object directly, see Remove Middle Man in `moving-features`.

Opposite: Replace Inheritance with Delegation.
