# Structural patterns

These combine objects into larger structures. The checks in `SKILL.md` apply to every pattern here. Most of them wrap an object, so read the identity check twice.

## Contents

[Adapter](#adapter), [Bridge](#bridge), [Composite](#composite), [Decorator](#decorator), [Facade](#facade), [Flyweight](#flyweight), [Proxy](#proxy)

## Adapter

Gives an existing object the interface that your code expects. It translates calls and data, and adds no rules of its own.

**Fits when**
- A library, legacy class, or outside service has the wrong shape, and you cannot or should not change it.
- Several services do the same job through different interfaces, and callers should treat them alike.

**Leave it when** you own the other class and can change its interface. Change it. Leave it too when one caller makes one call, because a line or two of conversion there is enough.

**Lighter:** a function that converts the arguments or the result.

**Steps**
1. Define the interface from what your code needs. Do not copy the vendor's names and options into it.
2. Create an adapter that holds the service, and implement one method at a time.
3. Convert in both directions: arguments, results, errors, and events.
4. Move callers to the interface, one at a time. Afterward, only the adapter should import the vendor's types.
5. Test the adapter against real recorded responses, including failures.

**Pitfalls**
- Differences in meaning hide behind matching names: cents and units, UTC and local time, 0-based and 1-based pages, `null` and an exception, an empty result and "not found".
- Vendor errors that pass through unconverted tie callers to the vendor. If you convert them, keep the original as the cause. If callers catch the old type today, keep it working.
- An interface with the abilities of only one vendor cannot be implemented by the second. One with only what all share hides features that callers need. Decide from the current callers.
- Business rules collect in adapters and then differ between vendors. Keep them outside.

**Easily confused:** a Facade simplifies several objects. A Decorator and a Proxy keep the interface. If your "adapter" adds a missing feature to objects that already have the right interface, it is a Decorator.

## Bridge

Splits one hierarchy into two that vary independently, and connects them with a reference. The high-level side calls the low-level side through an interface.

**Fits when** classes multiply by combination, such as `UrgentEmail`, `UrgentSms`, `NormalEmail`, and `NormalSms`, and both dimensions really grow.

**Leave it when** one dimension has a single variant, or the two are not independent. If most combinations need special handling, the split is in the wrong place.

**Lighter:** pass the low-level part as an argument or a constructor parameter. If the high-level side has no variants, stop there.

**Steps**
1. Write the grid of combinations that exist, and mark the ones that behave differently from what their row and column predict. Those decide whether the split works.
2. Choose the side that callers use as the abstraction. Define the interface of the other side from the small operations it needs.
3. Move one low-level variant into its own class, and pass it to the constructor. Continue with the rest.
4. Reduce the combined classes to the high-level variants, and delete them as they become empty.
5. Create valid pairs in one function if some pairs are not allowed.

**Pitfalls**
- An exception for one combination, such as "urgent SMS skips the footer", is easily lost in the split. Keep it, and keep it visible.
- `if (this.sender instanceof Sms)` in the abstraction means that the interface lacks an operation.
- Old class names may be stored, configured, or caught. Keep them as thin names if so.

**Easily confused:** Strategy varies one side. Adapter fits together two things that already exist, and Bridge separates one thing on purpose.

## Composite

Treats a single item and a group of items through one interface. A group passes the operation to its children and combines the results.

**Fits when** the data is a tree of any depth, and callers want the same operation on a leaf and a branch: totals, sizes, rendering, permissions.

**Leave it when** the depth is fixed at one or two levels, or the operations on leaves and groups have little in common.

**Lighter:** a recursive function over plain nested data, with a union type of leaf and group. This suits data that arrives as JSON, and makes new operations easy to add.

**Steps**
1. List the operations that make sense for both leaves and groups. Only these belong in the shared interface.
2. Implement the leaf, then the group, which holds children by the shared interface.
3. Put `add` and `remove` on the group only. Callers that build the tree know that they have a group.
4. Define the result for an empty group. Zero, nothing, and an error are different answers.
5. Replace the type checks in callers one at a time.

**Pitfalls**
- **Operations that make no sense on a leaf:** a leaf with `add()` that throws or does nothing moves an error from the compiler to the user. If the interface keeps gaining such methods, the types should stay separate.
- **Combining is not always addition:** averages, percentages, rounding, and discounts give a different result when done at each level than when done once at the top. Match what the old code did.
- **Cycles and shared nodes:** a group added to its own descendant recurses forever. A node with two parents is counted twice. Check in `add()` if input can cause either.
- **Depth:** trees from user input can overflow the stack. Limit the depth or use a loop.
- **Partial failure:** decide whether one failing child stops the rest.
- **Parent links and caches:** update both when a child moves. A cached total must be cleared all the way up.

**Easily confused:** a Decorator has one child and adds behavior. A Composite has many and combines them.

## Decorator

Wraps an object in another with the same interface, and adds behavior before or after the call. Wrappers stack.

**Fits when** there are several optional behaviors, different callers need different sets of them, and each behavior works through the same interface.

**Leave it when** every caller uses the same set in the same order. Write it in one place. Leave it too when the interface is wide, because each wrapper has to forward everything.

**Lighter:** higher-order functions: `withRetry(withLogging(send))`. Use the framework's middleware, or the language's decorator syntax, if the set is fixed when the code is written.

**Steps**
1. Define the interface shared by the core object and the wrappers. Keep it small.
2. Reduce the original to its core behavior.
3. Create one wrapper for each behavior. It takes the wrapped object, forwards every method, and returns the wrapped result unless it means to change it.
4. Assemble the stack in one function, in an order that you can justify, and give it a comment about the order.
5. Compare with the old code for every set of options that is used.

**Pitfalls**
- **Order changes results.** The outermost wrapper runs first on the way in and last on the way out. Compress before encrypting, because encrypted data does not compress. Retry around logging logs each attempt, and logging around retry logs once. A cache outside an access check serves data to people who should not see it. A discount before tax differs from one after it.
- **Identity and type:** the wrapped object is not `===` to the original. `instanceof` the original class fails, and so do lookups by reference. Unsubscribing fails if the wrapper was registered and the original is passed for removal.
- **Self-calls skip the wrapper:** when the object's `saveAll()` calls `this.save()`, it calls its own `save`, and the wrapper sees nothing. With inheritance the override would have run.
- **Missed methods and properties:** a method added later, a getter, an event, or an optional method that callers test for must be forwarded too.
- **Same wrapper twice:** double retry multiplies attempts, and double escaping corrupts text.
- **Unsafe wrappers:** retry repeats a payment or an email unless the call is idempotent. If a caller must never have a wrapper, such as a cache on billing, assemble its stack in a named function and test for it.
- **Async and errors:** a wrapper that forgets to return or `await` the inner promise loses the result and the error. `finally` work must run on failure as well.
- Removing one layer from the middle is hard. Build a new stack.

**Easily confused:** a Proxy controls access and often creates its object. In a Chain of Responsibility, stopping early is normal. Strategy replaces the inside of an object, and a Decorator adds to the outside.

## Facade

One simple entry point for a complicated set of classes or a library.

**Fits when** several callers repeat the same sequence of calls, or a subsystem needs one boundary to the rest of the application.

**Leave it when** there is one caller, or each caller needs different details. A facade with a parameter for every detail is as complicated as what it hides.

**Lighter:** a function that performs the common sequence, or a module that exports only what others may use.

**Steps**
1. Collect the sequences that callers use now. Compare them line by line, because small differences in order, options, or cleanup may be on purpose.
2. Write one method for each task, named after the caller's goal.
3. Decide who owns setup, shutdown, and errors.
4. Move callers one at a time. Let callers with unusual needs keep direct access.
5. Split the facade when its methods stop sharing collaborators.

**Pitfalls**
- It grows until everything depends on it. Watch for unrelated methods and for rules that belong in the domain.
- Swallowed or generic errors remove details that callers needed.
- One shared instance with state from the last call mixes up concurrent callers.
- Returning the subsystem's own objects lets the details out again.

**Easily confused:** an Adapter matches an interface that callers already expect. A Mediator is known to its participants and holds their rules, and the subsystem does not know that a Facade exists.

## Flyweight

Shares the part of the data that many objects have in common, and keeps the unique part outside.

**Fits when** a memory measurement shows a large number of live objects with a lot of repeated data, and this causes a problem.

**Leave it when** there is no measurement. Leave it too when the repeated data is strings or small values that the runtime may already share, or when the objects are short-lived.

**Lighter:** reference one shared object or an ID where each record had a copy. Load fewer objects at a time, or use typed arrays or columns.

**Steps**
1. Measure memory, and record which fields repeat.
2. Split the fields into shared ones, which never change, and unique ones.
3. Make the shared object immutable, including nested values. In JavaScript, `Object.freeze` is shallow.
4. Get shared objects from a factory that keys on every shared field. Build the key so that `("a", "bc")` and `("ab", "c")` differ.
5. Pass the unique values into methods, or keep them in a small context object that refers to the shared one.
6. Measure again. If the saving is small, revert.

**Pitfalls**
- **Mutable shared state:** changing one object changes all that share it. Find every write to the shared fields first, including writes from outside and lazy caches.
- **Identity:** two items that were different objects are now the same one. Code that compares references, or uses the object as a key, merges them.
- **The pool never shrinks:** if keys come from user input, it is a memory leak. Limit it, or use weak references.
- The key lookup or recalculation costs time on each call.

**Easily confused:** a cache avoids repeated work and may drop entries at any time. An object pool lends out mutable objects one user at a time. A Singleton is one object.

## Proxy

Stands in for an object, with the same interface, and controls access to it.

**Fits when** callers should not know about one of these: creation on first use, caching, permission checks, a remote call, or usage records.

**Leave it when** the object is cheap and local, or the caller needs to know. A network call behind a local-looking method hides delay and failure.

**Lighter:** a lazy getter, a memoized function, a check at the entry point such as a route guard, or the client's own cache and interceptor options.

**Steps**
1. Find the interface that callers use. If there is none, extract it. Subclass the service only as a last resort, because its constructor still runs.
2. Create the proxy with every member of that interface.
3. Add one concern, such as caching. Use separate wrappers for others.
4. Replace the object where it is created, so that no caller keeps the original.
5. Test the special paths: first use, failed creation, concurrent first use, denied access, and stale data.

**Pitfalls**
- **`this` and identity:** a method called on a JavaScript `Proxy` runs with `this` set to the proxy. Private `#fields`, and built-ins such as `Map` and `Date`, then throw a `TypeError`. Binding methods to the target fixes this, and then self-calls skip the proxy and each read returns a new function, unless you store the bound one. An object that passes `this` to others hands out the original.
- **Cache keys:** include every argument that changes the result, and the user or tenant if the result depends on them. A cache with one slot returns the first answer for every request.
- **Cached objects are shared:** a caller that changes a cached result changes it for everyone. Copy or freeze it. Check that writes clear the right entries.
- **Failures:** decide whether an error or a missing result is cached. Clear a stored promise if it rejects.
- **Lazy creation moves errors:** a bad configuration that stopped the application at startup now fails at the first request.
- **Permission checks** protect only calls that go through the proxy.
- Making a synchronous method asynchronous changes the interface, so the result is no longer a drop-in replacement.

**Easily confused:** a Decorator adds behavior and is stacked by the caller. An Adapter changes the interface. JavaScript's `Proxy` is a language feature that can implement any of the three. A hand-written wrapper is usually easier to read and debug.
