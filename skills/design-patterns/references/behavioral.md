# Behavioral patterns

These divide work between objects and control how they communicate. The checks in `SKILL.md` apply to every pattern here.

## Contents

[Chain of Responsibility](#chain-of-responsibility), [Command](#command), [Iterator](#iterator), [Mediator](#mediator), [Memento](#memento), [Observer](#observer), [State](#state), [Strategy](#strategy), [Template Method](#template-method), [Visitor](#visitor)

## Chain of Responsibility

Passes a request along a list of handlers. Each one can handle it, pass it on, or both.

**Fits when** the set or order of handlers differs by route, tenant, or configuration, or other teams add handlers. Validation steps, approval levels, and middleware are common cases.

**Leave it when** the steps are fixed. A function with early returns shows the same thing on one screen.

**Lighter:** an array of functions and a loop that stops at the first result. If the framework has middleware, use it.

**Steps**
1. Write down the current order, and for each step whether it stops, continues, or changes the request.
2. Choose one rule for the whole chain: the first match wins, or every handler runs. State it where the chain is built.
3. Give each handler the same signature. Return an explicit "not handled", so that `null`, `0`, or `false` can be real answers.
4. Move one step at a time, from the first.
5. Build the chain in one place, and define what happens at the end.

**Pitfalls**
- **Nothing handles the request:** it disappears without an error. End the chain with a default or an explicit failure, whichever matches the old code.
- **Order is part of the behavior:** a general handler before a specific one hides it. Put authentication before anything that acts for the user. Do not sort or register handlers by import order.
- **Forgotten `next`:** one missing call or `return` stops the request, or lets it be handled twice.
- **Partial effects:** handlers before the one that stops may already have changed the request or saved something.
- It is hard to see who handled a request. Record the handler's name.

**Easily confused:** a Decorator always passes the call on. Observer tells every listener, and none of them can stop the others by design. In a Command, the receiver is known in advance.

## Command

Turns an action and its arguments into a value that can be stored, sent, and run later.

**Fits when** actions are queued, scheduled, retried, logged, grouped, or undone.

**Leave it when** the action runs at once and is then forgotten. Call the method.

**Lighter:** a closure, for a button or a callback. An object `{ run, undo }` for undo. A plain record such as `{ type, payload }` with a map of handlers if it is stored or sent.

**Steps**
1. List what each action needs. Capture values when the command is created, unless it should see later changes.
2. Move one action into a command, and let the old entry point create and run it.
3. For undo, save what is needed at the moment of execution, before the change.
4. Keep the history in one place. In new code, add a command only after it succeeds. In existing code, keep the current order of recording and changing, because a failure in between shows the difference. A new change to the same state clears the redo list.
5. For a queue, store plain data with a version and an ID. Closures and live objects cannot be stored.

**Pitfalls**
- **Undo cannot take back outside effects.** An email, a payment, or an API call has already happened. Use a compensating action such as a refund, delay the effect until undo is no longer possible, or keep the action out of the history and tell the user that it cannot be undone. An action that changes nothing in the undoable state should leave the redo list alone.
- **Inverse operations may not be exact:** adding 10% and removing 10% gives a different number, and `remove` then `add` loses the position. Save the old value.
- **Redo must repeat the same result:** a command that reads the clock, a random number, or a new ID gives a different one the second time.
- **References go stale:** a command that holds an object acts on whatever that object is later. An undo after someone else's edit overwrites it.
- **Retries run twice:** make the handler idempotent, with the command's ID as the key.
- **A group that fails halfway** must undo the finished parts, in reverse order.
- Limit the length of the history, and keep secrets out of logged commands.

**Easily confused:** a Strategy is a way to do a job, and a Command is the job. Memento stores state, and a Command can hold one for its undo.

## Iterator

Walks a collection without showing how it is stored.

**Fits when** the structure is complicated or remote, such as a tree, a graph, or a paged API, and several callers need to walk it.

**Leave it when** the collection is a list. Return it, or a read-only view.

**Lighter:** a generator. In almost every modern language, implement the built-in protocol: `Symbol.iterator`, `Symbol.asyncIterator`, `__iter__`, `Iterable`, or `Enumerable`. Custom `hasNext` and `getNext` classes cannot be used with the language's loops.

**Steps**
1. Find the loops that callers wrote, and note the order each one visits.
2. Write one generator for each order, named after it: `depthFirst()`, `byDate()`.
3. Create the state inside the call, so that each loop starts fresh.
4. Replace the callers' loops one at a time.

**Pitfalls**
- **Changes during a loop:** the result depends on the language: an error, a skipped item, or an endless loop. Take a snapshot, or collect the changes and apply them afterward.
- **One use only:** a generator is empty after the first pass, and the second loop does nothing without an error. Return an object that creates a new one each time.
- **Laziness:** work and errors move from the call to the loop. The data may have changed, or the connection closed, by then.
- **Early exit:** release files and cursors in a `finally` block. A `break` in `for...of` triggers it, but manual `next()` calls do not.
- **Paged data** can repeat or skip items when rows change between pages. Use a cursor.

**Easily confused:** a Visitor decides what to do with each element, and an Iterator decides which comes next.

## Mediator

Objects report to one coordinator, and the coordinator decides what the others do.

**Fits when** a group of objects call each other in many directions, and the rules between them change or keep the objects from being reused. Form fields that enable and fill each other are the usual case.

**Leave it when** there are two or three objects, or calls go one way.

**Lighter:** a parent component or an ordinary function that calls each object and passes results along. In UI frameworks, state held by the parent already does this.

**Steps**
1. Draw who calls whom. If the arrows do not form a tangle, stop.
2. Create the coordinator with a named method for each event, such as `countryChanged(value)`. One `notify(sender, "event")` method with string checks is harder to read and type.
3. Move one interaction at a time from the objects into the coordinator. Keep the order of effects.
4. Let the objects depend on a small interface or a callback.
5. Split the coordinator by workflow when it grows.

**Pitfalls**
- **It collects everything.** The rules between objects belong there. The rules of each object stay in the object.
- **Loops:** a change to A updates B, B reports a change, and the coordinator updates A. Skip the update when the value is the same, or separate user changes from program changes.
- An event during another one can see half-updated objects. Finish one first, or queue the next.
- A global message bus hides the connections, so nobody can say what an event does.

**Easily confused:** an Observer's publisher does not know the listeners. A Mediator can use events to hear from its objects, and it still holds the rules. A Facade works in one direction.

## Memento

Saves a snapshot of an object's state that only the object itself can read, and restores it later.

**Fits when** undo, drafts, or rollback need earlier states, and exposing the fields would break the object's rules.

**Leave it when** the state is already plain or immutable. Keep the old value.

**Lighter:** a list of previous immutable values, the command's own saved value, or a database transaction.

**Steps**
1. List the fields that define the state. Leave out caches, connections, and listeners.
2. Add a method that returns a snapshot and one that restores it. Give outside code an opaque value: a class with private fields, a closure, or a private `WeakMap` in JavaScript.
3. Copy nested data both when you save and when you restore. If you restore the stored object itself, the next edit changes the history.
4. Restore everything or nothing. Then update what is derived from the state, and notify listeners if the old code did.
5. Set a limit for the history.

**Pitfalls**
- **Size:** a full copy for each keystroke uses a lot of memory. Group small edits, set a limit, store differences, or use structures that share unchanged parts.
- **Exposed internals:** if the snapshot has public fields, other code will read them, and you can no longer change the object's structure. Freeze it at least.
- **Stored snapshots** outlive the code. Add a version, and handle old ones. Do not store secrets by accident.
- **Outside links:** restoring an object does not restore the records, files, or messages it refers to.
- A snapshot applied to a different object of the same class should fail, unless you mean to allow it.

**Easily confused:** Prototype makes a second object to use. Command stores an action, and Memento stores a state. They work together for undo.

## Observer

Objects subscribe to a publisher, and it calls them when something happens.

**Fits when** the listeners are added and removed while the program runs, or the publisher must not depend on them because of module boundaries or plugins.

**Leave it when** the listeners are fixed and known, their order matters, or the publisher needs their results. Direct calls in one function are easier to follow and debug.

**Lighter:** a callback parameter, or the platform's own tool: `EventEmitter`, `EventTarget`, signals, a reactive store, or language events.

**Steps**
1. Separate the core action from the reactions. A reaction that must succeed for the action to be valid is part of the action, and stays a direct call.
2. Define each event's name and data. Send the data in the event, because a listener that reads it from the publisher may see a later state. List the changes that notify nobody today, and decide on each.
3. Decide on order, errors, and timing before you write the publisher. For reactions that exist now, match the old code. For new outside listeners, call them after the existing reactions, and catch and report their errors so that they cannot fail an action that is already done.
4. Decide whether each object has its own listeners or all objects share one publisher. Return an unsubscribe function from `subscribe`, and connect it to the listener's lifetime.
5. Move one reaction at a time, and register them in the original order.

**Pitfalls**
- **Order:** most implementations call listeners in the order they subscribed. This can change when the setup code moves. If one reaction needs another to come first, call them in one listener.
- **Exceptions:** in a simple loop, and in Node's `EventEmitter`, a listener that throws stops the ones after it, and the error reaches the publisher's caller. Catching each error keeps the others running and hides the failure from that caller. These are different behaviors. For existing reactions, choose the one the old code had.
- **Async listeners:** the publisher does not wait for them, and a rejection may be unhandled. If the caller waited before, it must wait now.
- **Re-entrancy:** a listener that triggers the same event runs before the first round is over. Later listeners then see the newer event before the older one. Queue the events, or forbid it.
- **Changes during a round:** removing a listener while looping over the live list skips the next one. Loop over a copy, and decide whether a listener removed during the round is still called.
- **Leaks:** the publisher keeps every listener alive. A component that subscribes on each render or request and never unsubscribes leaks memory and runs many times.
- **Removal needs the same function:** `off(this.save.bind(this))` removes nothing, because `bind` creates a new function. Store it. Decide what happens if the same function subscribes twice.
- **Late subscribers** miss earlier events. If they need the current state, send it on subscribe.
- **Transactions:** an event sent before the commit tells listeners about something that may be rolled back.

**Easily confused:** a Mediator holds the rules between known objects. Chain of Responsibility stops when a handler takes the request. Publish-subscribe through a broker adds delivery, retries, and duplicates.

## State

Moves the behavior for each status into its own object. The owner delegates to the current one and replaces it when the status changes.

**Fits when** several methods branch on the same status, each status has a lot of its own behavior, and statuses are added or changed.

**Leave it when** there are a few statuses and short branches, or only the allowed transitions are complicated.

**Lighter:** a transition table such as `{ draft: { submit: "review" } }` with the actions beside it. A union type with one shape for each status also prevents impossible field combinations.

**Steps**
1. Write the full table first: every status against every action, with the result, the next status, and the error. Fill the empty cells from what the code does now.
2. Create an object or a map of functions for each status. Move one status at a time, and leave the old branches for the rest.
3. Decide who changes the status. The owner is better if you want to see all transitions in one place. The states are better if each has many of its own rules.
4. Keep the stored value a plain string, and convert it when you load and save. Keep a rule for unknown values.
5. Make a missing case fail early. In a typed language, require every action on every status, such as `Record<Status, Handlers>` in TypeScript. Elsewhere, test every cell of the table.
6. Delete the conditionals when all statuses have moved.

**Pitfalls**
- **Silent cells:** the old code may ignore an action in some statuses and throw in others. A base state with one default changes one of them.
- **Shared state objects:** if one instance serves all owners, it must hold no data. If each has its own, data such as a retry count is lost when the status changes.
- **Order in a transition:** decide whether exit actions, the change of status, and entry actions happen before or after the side effects. If the side effect fails, the status should be what the old code left.
- **Re-entrancy:** an entry action that triggers another transition can leave the older one to finish last.
- **After `this.setState(next)`,** the rest of the method still runs in the old state.
- **Code that skips the object:** queries, jobs, and other services may write the status directly.

**Easily confused:** a Strategy is chosen from outside and does not replace itself. If callers pick the "state" and it never changes, it is a Strategy.

## Strategy

Puts each way of doing a task behind the same signature, so that one can be exchanged for another.

**Fits when** two or more algorithms exist, they are chosen by configuration, data, or the caller, and they change separately. Shipping rates, pricing rules, and export formats are common cases.

**Leave it when** there are a few short, stable branches in one place. Leave it too when the variants differ only in values, because a table of values is enough.

**Lighter:** pass a function, or use a map from key to function. This is the normal form in languages with first-class functions. Use classes when a strategy has several methods or its own dependencies.

**Steps**
1. Compare the branches. List what each reads, changes, returns, and throws. Look for code that runs before or after all of them.
2. Choose one signature with only what the strategies need. If one needs far more than the others, they may not be the same task.
3. Extract one branch at a time, and call it from the old conditional.
4. When all are extracted, replace the conditional with the lookup. Keep the old default for unknown keys. A rule that applied before all the branches stays as a check before the lookup, with a flag on any strategy that is exempt.
5. Make the choice in one place.

**Pitfalls**
- **Unknown keys:** the old `default` branch may have been a silent fallback or an error. See the lookup note in the checks in `SKILL.md`. A map also needs the same case and type as the old comparison.
- **Branches that are not exact matches:** `if (weight > 20)` before `if (type === "express")` depends on order. A map by type loses that. Keep such rules as an ordered list of condition and function.
- **Fall-through and shared variables** in a `switch` carry work from one branch to another.
- **State in shared strategies:** one instance used by several callers must not store data from a call.
- **Same signature, different promise:** one that rounds, returns `null`, or is async when the others are not forces callers to check which they have. If the old branches differed, keep that and report it.
- Methods passed as functions lose `this`.

**Easily confused:** see State and Command above. Template Method does this with subclasses. In a Bridge, the side that holds the reference has variants too.

## Template Method

A base class fixes the order of the steps, and subclasses fill in some of them.

**Fits when** a hierarchy already exists for good reasons, and its members repeat the same steps in the same order. Framework base classes also use it.

**Leave it when** you would create the hierarchy only to share the steps, or an object needs to vary in two ways.

**Lighter:** a function that takes the varying steps as arguments: `importFile(file, { parse, validate })`.

**Steps**
1. Line up the methods and mark each step as the same, different, or missing. Check the order in every one.
2. Extract the steps in each subclass, with the same names and signatures.
3. Move the main method to the base class, and prevent overriding if the language can.
4. Make required steps abstract. Give optional steps an empty default, and document when each runs.
5. Delete the copies one subclass at a time.

If the `generalization` skill is available, use its Form Template Method.

**Pitfalls**
- A subclass whose order differs does not fit. Flags such as `skipValidation()` for one subclass show that the skeleton is wrong.
- If the base constructor calls a step, the step runs before the subclass's fields are set.
- Required calls to `super` in a hook get forgotten. Let the base do its part in the main method, and call an empty hook after it.
- A new step name may match a method that a subclass already has, and override it by accident.
- An override that disables a step may break what callers expect from the base type.
- Each additional step makes it harder to follow the code between two files. Keep the number small.

**Easily confused:** Strategy passes the varying part in. Factory Method is one step that creates an object.

## Visitor

Moves operations out of a set of classes. Each class has an `accept` method that calls the visitor's method for that class.

**Fits when** the set of types is stable, new operations are added often, and the language has no good pattern matching. Syntax trees and document formats are the usual case.

**Leave it when** types are added often, or there are one or two operations. See the lighter forms.

**Lighter:** if the elements are classes and types are added often, a method on each class, because a new type is then one file. If they are plain data, or operations are added often, a union type and an exhaustive `switch` or match for each operation, or a map from type to function. Python has `singledispatch`. The `accept` method is then unnecessary.

**Steps**
1. List types against operations, and check in the history which side grows.
2. Define one visit method for each concrete type, with distinct names such as `visitImage`.
3. Add `accept(visitor)` to every concrete class. It returns the result of the visit.
4. Move one operation at a time into a visitor.
5. Decide who walks the children: the elements, the visitor, or an iterator. Use the same choice everywhere.

**Pitfalls**
- **A new type changes every visitor.** If visitors have an empty default, a new type is skipped without an error. Make a missing case fail, at compile time if possible.
- **A subclass without its own `accept`** is visited as its parent.
- **Order:** parent before children and children before parent give different results. Match the old code.
- **State in the visitor:** a visitor used twice keeps the totals of the first run. Create a new one each time.
- **Private data:** visitors need access to the elements' data. If that means exposing internals, keep the operation as a method.
- Changing the structure during a visit has the same problems as in Iterator.
- Classes you do not own have no `accept`. Use a `switch` or a map.

**Easily confused:** an Iterator supplies the elements. A Command is one action. A Strategy is one algorithm, and a Visitor is one operation with a version for each type.
