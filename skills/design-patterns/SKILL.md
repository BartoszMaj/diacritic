---
name: design-patterns
description: Decide whether a design pattern fits a problem, choose the right one, and apply it in the form the language and codebase favor. Covers the 22 classic patterns, including Factory Method, Abstract Factory, Builder, Prototype, Singleton, Adapter, Bridge, Composite, Decorator, Facade, Flyweight, Proxy, Chain of Responsibility, Command, Iterator, Mediator, Memento, Observer, State, Strategy, Template Method, and Visitor. Use whenever the user names a pattern, asks which pattern to use or how two of them differ, wants to restructure code around one, asks whether an existing pattern is overkill or can be removed, or describes a problem that patterns address, such as swappable algorithms, undo and redo, plugins, event notification, middleware, state machines, wrapping a third-party API, or a class for every combination of options, even if they do not name a pattern.
---

# Design patterns

A design pattern is a known arrangement of code for a problem that keeps coming back. It makes one kind of change easier and charges for it with more parts and more places to look. Start from the problem. Often a function or a language feature solves it, and "no pattern" is a complete and useful answer.

Recommend first. Do not restructure code unless the user asked for the change. If they asked only which pattern to use, answer and stop. If they told you to use a pattern that does not fit, say so and offer the alternative before you write any code.

## 1. Decide whether you need a pattern

1. **State the problem without naming a pattern.** Write one sentence about what is hard to do, or what goes wrong. If the user named a pattern, find the problem behind the request.
2. **Name the change the pattern would make easier, and the evidence that it happens.** Evidence is: two or more variants that exist now, git history that shows the same edit repeated, a written requirement, or code outside your control that has to plug in. "We might need it later" is not evidence.
3. **Try the lighter forms first**, in the table below.
4. **Compare the cost.** Count the types, files, and hops a reader follows before and after. If the pattern costs more than the change it eases, leave it out.

| Need | Try first |
|---|---|
| Choose one of several behaviors | A function parameter, or a map from key to function |
| Choose one of several values | A lookup table |
| Create an object with many options | Named or default arguments, or an options object |
| Hide which class is created | A plain function that returns it |
| One shared instance | Create it once at startup and pass it in, or export it from a module |
| Add behavior around a function | A higher-order function, or the framework's middleware |
| Walk a collection | The language's iterator protocol, or a generator |
| Operate on a fixed set of types | A union type with an exhaustive `switch` or match |
| Tell other code that something happened | A direct call, a callback, or the platform's event emitter |
| Undo with small state | Keep the previous immutable values in a list |
| A simple state machine | A status field and a table of allowed transitions |

A lighter form that solves the problem is often the same pattern without the classes. Say so if the user asked for it by name: "a map of functions is Strategy in this language."

Leave the pattern out when:

- There is one implementation and no second one is needed now. An interface that isolates a slow or external dependency in tests is a fair exception, if the tests use it.
- The framework or standard library already provides it. Use theirs.
- The code is short, rarely changes, and reads clearly as it is.
- The team would have to learn the pattern to follow code that was easy before.

If one request holds several problems, decide each one separately. The answers often differ.

## 2. Choose a pattern

Match the problem, then read the entry before you recommend or apply it: [creational](references/creational.md), [structural](references/structural.md), [behavioral](references/behavioral.md).

| What you see | Consider |
|---|---|
| Subclasses of one class each need to create a different object inside shared logic | Factory Method |
| Objects that must come from the same family, such as one vendor or theme | Abstract Factory |
| An object built in several steps, or several outputs from the same steps | Builder |
| Copying a configured object without knowing its class | Prototype |
| A resource that must exist once per process | Singleton, after reading its risks |
| A useful class or API with the wrong interface | Adapter |
| Two independent dimensions that multiply into a class for each combination | Bridge |
| A tree where one item and a group are treated alike | Composite |
| Optional behaviors combined in different sets around one interface | Decorator |
| Callers that repeat the same steps against a complicated subsystem | Facade |
| So many similar objects that measured memory is a problem | Flyweight |
| Control over access to an object: lazy, cached, remote, or guarded | Proxy |
| Several handlers, where the order or set varies and any can stop the request | Chain of Responsibility |
| Actions that are queued, logged, retried, or undone | Command |
| Traversal of a complicated structure that callers should not know | Iterator |
| Many objects that all call each other | Mediator |
| Snapshots of an object whose internals must stay private | Memento |
| A changing set of listeners for something that happens | Observer |
| The same branching on a status in many methods, with rules for moving between statuses | State |
| Several ways to do one task, chosen from outside | Strategy |
| Subclasses that share the steps of an algorithm and differ in some | Template Method |
| Many operations over a stable set of types | Visitor |

### Tell lookalikes apart

Many patterns have the same class diagram. Choose by who decides and what changes:

- **Strategy, State, Command:** the caller picks a Strategy, and all of them do the same job. A State is replaced during the object's life, by itself or its owner, according to rules. A Command is an action with its arguments, kept to run later, again, or in reverse.
- **Adapter, Decorator, Proxy, Facade:** an Adapter changes the interface. A Decorator keeps it and adds behavior, and the caller stacks as many as it wants. A Proxy keeps it and controls whether, when, or where the call reaches the object. A Facade gives a new, smaller interface to several objects.
- **Factory Method, Abstract Factory, Builder:** a Factory Method is one overridable method that returns one object. An Abstract Factory is an object that creates several matching ones. A Builder assembles one object over several calls. A plain function that picks a class is none of these, and is often enough.
- **Mediator, Observer:** a Mediator knows the participants and holds the rules between them. An Observer's publisher does not know who listens or what they do.
- **Template Method, Strategy:** Template Method varies steps by subclass and is fixed when the object is created. Strategy varies them by a value passed in, and is easier to test and combine. Prefer Strategy unless the hierarchy already exists.
- **Bridge, Strategy:** a Bridge separates two dimensions that both have variants. If only one side varies, it is Strategy.
- **Chain of Responsibility, Decorator:** a handler may stop the request. A Decorator is expected to pass the call on and keep the contract.

If two still fit, take the one with fewer new types.

## 3. Apply it

Use the form the language and codebase favor. Functions, closures, modules, and records are valid participants, and class diagrams from other languages are only a guide. For Ruby, see [Ruby examples](references/examples-ruby.md). For TypeScript and JavaScript, see [TypeScript examples](references/examples-typescript.md). Each has a contents list and one section for each pattern, so read only the sections you need, and the notes at the top. Search for how the codebase already solves the same problem, and follow that. Name things after the domain, such as `ShippingRate`. Add the pattern name only if it helps the reader.

**New code:** write the simplest version for the cases that exist. Add the seam where they differ and nowhere else.

**Existing code:** behavior must stay the same.

1. Have tests that cover every branch you will move, or write some that capture what the code does now, including odd results. Keep a copy of the original outside the source tree, and compare both versions on many inputs.
2. Take one problem at a time. Create the new structure next to the old code, move one variant or operation at a time, and run the tests after each.
3. Switch callers over. Delete the old path when nothing uses it.
4. Fix no bugs on the way. Report them.

When you merge copies that have drifted apart, first list every difference. Keep each one as a visible option until the user agrees that it is a mistake.

A new extension point, such as a plugin hook, has no old behavior to match. Choose its rules, keep the existing callers unaffected by it, and list those rules in the report.

If the `refactoring` skill is available, follow it for the process. If it is unclear what is wrong with the code, start with `code-smells`. For the smaller steps, these help if they are available: `simplifying-conditionals` and `organizing-data` cover branches and type codes, `generalization` covers hierarchies, and `simplifying-method-calls` covers changed signatures.

**A pattern that does not pay for itself:** the signs are an interface with one implementation that no test replaces, a factory that only calls a constructor, a wrapper that only forwards, an event with one fixed listener, or a class whose only method could be a function. Before you remove it, look in the history for why it was added, and search tests, configuration, plugins, reflection, and code outside the repository for other uses. Then inline it one step at a time. Inlining can change timing and error handling, so apply the checks below to removal too.

## Checks that apply to every pattern

- **Unknown and default cases:** find what the old code did with an unknown, null, or differently cased value, and keep that result. In JavaScript, a plain object used as a lookup table also finds inherited keys such as `constructor`. Use a `Map`, or check own keys.
- **Order and timing:** list the side effects in their current order, including which error comes first. Wrapping, queueing, and notifying all move code to another moment. Do not turn a synchronous call into an asynchronous one.
- **Errors and partial work:** find what has already happened when step two of three throws, and who catches it.
- **Identity and type:** a wrapper is a different object. Check `===`, map and set keys, `instanceof`, class names, serialization, and code that keeps a reference to the unwrapped one.
- **`this` and private state:** methods moved into another object or passed as values lose their `this`. Bind them, or pass what they need.
- **Lifetime and sharing:** know who creates each object, how many requests or users share it, and who disposes of it. An object that was created for each call and is now shared must hold no data from the call.
- **Outside contracts:** stored data, public exports, and constructor signatures stay the same unless the user agrees to change them.

## If you cannot ask the user

Choose the simplest option that solves the stated problem, and report the choice. If they told you to apply a pattern that you would not choose:

- **It only adds cost:** apply it in its lightest form, and say what you would do instead and why.
- **It would cause a fault,** such as data shared between requests or a failure that no longer stops the next step: do not build it. Explain the fault, and give the alternative.

Leave out any part you cannot do without a change in behavior, and report it.

## Report

For a recommendation, give the points below. A short "no" needs only the first two and the last. For several problems, use one table row for each.

1. The problem in one sentence, and your answer: a named pattern, a lighter form, or no change.
2. The change it makes easier, and the evidence that this change happens.
3. What it costs, the closest alternative, and why you did not choose it.
4. A short sketch in the project's own language and names, if a structure is recommended.
5. What would change your answer, such as a third variant.

After changing code, also give the parts you added or removed, how you checked that behavior is the same with the test results before and after, what you left alone, and any existing behavior that looks like a bug.

## Source

Based on [Design Patterns](https://refactoring.guru/design-patterns) from Refactoring.Guru, with its [Ruby](https://refactoring.guru/design-patterns/ruby) and [TypeScript](https://refactoring.guru/design-patterns/typescript) pages. The code examples are original.
