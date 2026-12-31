---
name: generalization
description: Reshape class hierarchies and shared interfaces without changing what the program does, using Pull Up Field, Pull Up Method, Pull Up Constructor Body, Push Down Method, Push Down Field, Extract Subclass, Extract Superclass, Extract Interface, Collapse Hierarchy, Form Template Method, Replace Inheritance with Delegation, and Replace Delegation with Inheritance. Use whenever the user wants to remove code duplicated across sibling classes, create or merge a base class, move a member up or down a hierarchy, split rare features into a subclass, define an interface, protocol, trait, or mixin, share an algorithm whose steps differ, replace inheritance with composition, or fix a subclass that ignores or breaks what it inherits, even if they do not name the technique.
---

# Generalization

A hierarchy helps when a subclass really is a kind of its parent and shared code sits at the level where all of it applies. These twelve techniques move members to the right level, add or remove levels, and switch between inheritance and delegation.

Each technique preserves behavior. Inheritance connects code that is far apart, so a move that looks harmless in one file can change another class. Before starting, have tests that create every concrete class in the hierarchy, including the parent if it is ever created directly, and call both its own and its inherited methods. If there are none, write some that capture what each class does now. Keep a temporary copy of the original and compare the two versions on the same calls: return values, the type of each error and any message the code writes itself, the order of side effects, and serialized output. Messages from the language runtime may contain class names and can differ. Move one member at a time and run the tests after each. If the `refactoring` skill is available, follow it for the overall process. If it is unclear what is wrong, start with `code-smells`.

## Decide whether you need a hierarchy

Follow what the codebase and language favor. Many use composition or plain functions, and some have no inheritance. Use the first option that is enough:

1. **A shared function.** Best when the duplication is a calculation or a formatting rule. Pass in the values it needs.
2. **An object the classes hold.** Best when the shared part has its own state, or a class needs several independent shared parts.
3. **An interface, protocol, trait, or structural type.** Best when callers need to treat the classes alike but the code differs. Traits, mixins, and default methods can also share code.
4. **A superclass.** Use it when every subclass can stand in for the parent wherever the parent is accepted, and they share both data and behavior.

Do not build a hierarchy when:

- The classes only share code, and nothing treats them as the same kind of thing.
- The code looks alike today but changes for different reasons.
- They vary in two independent ways, such as size and color. One hierarchy would need a class for every combination.
- An object must change its kind during its life. Use a state or strategy object.
- Only one subclass would exist, and no second one is needed now.

## Choose a technique

Steps for each are in [references/techniques.md](references/techniques.md). Read the entry before applying one.

| What you see | Use |
|---|---|
| The same field in several subclasses | Pull Up Field |
| The same method in several subclasses | Pull Up Method |
| Subclass constructors that start with the same code | Pull Up Constructor Body |
| A parent method that only some subclasses use | Push Down Method |
| A parent field that only some subclasses use | Push Down Field |
| A class with features used only by some of its objects | Extract Subclass |
| Two classes of the same kind with shared data and behavior | Extract Superclass |
| A member that some subclasses share and others must not have | Extract Superclass, as a level between |
| Callers that need only part of a class, or that should accept several classes | Extract Interface |
| A parent and subclass that are almost the same | Collapse Hierarchy |
| Subclass methods with the same steps in the same order, and different details | Form Template Method |
| A subclass that uses only part of its parent, or cannot stand in for it | Replace Inheritance with Delegation |
| A class that forwards everything to one object and is a kind of that object | Replace Delegation with Inheritance |

Three pairs undo each other: pulling up and pushing down, extracting and collapsing, and the last two. If you are about to reverse a recent change, check the history for the reason it was made.

When several apply, change the relationship first if it is wrong, because pulling members into a parent that should not exist is wasted work. Then move fields up, then the methods that use them, then constructors. When moving down, move methods before the fields they use.

## Checks that apply to every technique

List the whole hierarchy first: parents, subclasses, interfaces, and mixins. Then, for each member you move, check:

- **Same name, different meaning:** two subclasses may both have `limit` or `close()`, with different units, rounding, defaults, or effects. Compare the bodies, values, and callers. If the meanings differ, leave both where they are.
- **Overrides and `super`:** find every version of the method, and every call to `super`. A subclass that keeps its override does not see the pulled-up version. A `super` call moved to another level reaches a different method. A subclass that inherited one version may now inherit another. Keep the order of calls before and after `super`.
- **Siblings:** a member added to the parent appears on every subclass, including ones that never had it. This can satisfy checks such as `if (x.refund)`, `hasattr`, or `respond_to?`, or hide a missing method that used to fail.
- **Construction order:** the parent's constructor usually finishes before the subclass sets its own fields. If it calls a method that a subclass overrides, that method sees unset fields. In JavaScript, a field declared in the subclass is set after `super()` returns and overwrites what the parent assigned. This applies even to a bare `name;`. In Python, the parent's `__init__` runs only if it is called.
- **Private and static names:** moving a private member may require wider visibility, and that can turn two unrelated methods with one name into an override. JavaScript `#x`, Python `__x`, and private fields in Java belong to the class that declares them, so moved code cannot reach the subclass's version. Static members and constants, and fields in Java and C#, are often looked up by the class named in the code. A moved method that reads `RATE` may get the parent's. Have each class return its own value from an overridden getter. Looking the constant up on the object's class, as in `this.constructor.RATE`, gives a different answer if a deeper subclass redefines it.
- **Type checks and names:** search for `instanceof`, `isinstance`, `switch` on type, `catch` clauses, `constructor.name`, and `getClass()`. Search for class names in stored data, ORM type columns, job queues, dependency injection, routes, translation keys, and log filters. Changing a class's name or parent changes what these match.
- **Stored and transmitted shape:** moving a field can change the order of keys, the database table a column belongs to, or whether a serializer sees it. Wrapping an object can nest its output. Keep the outside form the same with a mapping. If it has to change, stop and ask the user, because it needs a migration.
- **Code you cannot see:** if a class is part of a published package or a public API, outside code may subclass it, call its protected members, or create it. A new abstract method or a changed constructor breaks those subclasses. Keep old names and signatures working, and give new hooks a default. An `export` used only inside an application is different: search the repository, and if every caller is there, change them. Either way, report each public member that a class no longer has.
- **Framework hooks:** annotations, decorators, reflection, and lifecycle methods may be read only from the class that declares them.

If a check fails and you cannot ask the user, leave that member or class as it is, continue with the parts that are safe, and report what you left and why.

## Report

Tell the user the hierarchy before and after, which members moved, and the test results before and after. List the members you left in place because they only look alike, any class name, constructor, or type check that outside code may depend on, and any existing behavior that looks like a bug, such as an override that forgets to call `super`. Do not fix bugs as part of the refactor.

## Source

Based on [Dealing with Generalization](https://refactoring.guru/refactoring/techniques/dealing-with-generalization) from Refactoring.Guru.
