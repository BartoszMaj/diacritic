# Creational patterns

These control how objects are created. The checks in `SKILL.md` apply to every pattern here.

## Contents

[Factory Method](#factory-method), [Abstract Factory](#abstract-factory), [Builder](#builder), [Prototype](#prototype), [Singleton](#singleton)

Designs often start with a plain function that creates the object, and move to one of these when that is no longer enough. Do not skip ahead.

## Factory Method

A base class runs shared logic and calls an overridable method to create the object that logic needs. Each subclass creates a different one.

**Fits when**
- A hierarchy of creators already exists, and each member needs its own product.
- A framework lets users replace an object that it creates internally.

**Leave it when** the only reason for the subclasses would be to choose a class. That is a parallel hierarchy with no other purpose.

**Lighter:** a function that takes a key and returns the object, or the creation function passed in as an argument. Use the same function to reuse or pool objects, since a constructor in most languages has to return a new one.

**Steps**
1. Give the products a shared interface with only what the shared logic uses.
2. In the base class, move the constructor call into one method that returns that interface.
3. Override the method in one subclass at a time. Move the matching branch out of the base method, and run the tests after each.
4. When no branches are left, make the base method abstract. If there is a sensible default, keep it.

**Pitfalls**
- If the base constructor calls the factory method, the override runs before the subclass's own fields are set. Call it later, or pass the product in.
- An abstract method breaks subclasses outside the repository. Give it a default there.
- Creation that used to happen once may now happen on each call.
- Changing from `new X()` to a function that may return an existing object lets callers share state they used to own.

**Easily confused:** a static `create()` or a function with a `switch` is a simple factory and needs no subclasses. Abstract Factory creates several related products. Template Method is the general form, and a factory method is often one of its steps.

## Abstract Factory

One object creates a set of products that belong together. Swapping the object swaps the whole set.

**Fits when** there are at least two families with at least two products each, and mixing families is an error. Examples are the client, webhook parser, and refund handler of one payment vendor.

**Leave it when** there is one product type, one family, or mixing is harmless.

**Lighter:** an object or module for each family that holds the creation functions, chosen once at startup: `const vendor = vendors[config.vendor]`. In a dynamic language this is the whole pattern. A dependency injection container can do the same.

**Steps**
1. Draw a table of product types against families. Empty cells mean that the families do not match. Settle those before you write code.
2. Define an interface for each product type, and one factory interface with a creation method for each.
3. Implement one family, move its callers over, and then add the next.
4. Choose the family in one place at startup, and pass the factory to the code that creates products.
5. Search for direct constructor calls that remain. One of them can bring back a mixed set.

**Pitfalls**
- Adding a family is easy. Adding a product type changes the interface and every factory. If product types change more often than families, this is the wrong shape.
- If the family varies by tenant or request, choose it for each request. A factory chosen once and kept in a global gives one tenant's products to another.
- A family that cannot support a product should fail when it is chosen, before any work is done.

**Easily confused:** Builder makes one object in steps. Factory Method makes one product by overriding a method. Bridge links two dimensions, and an Abstract Factory can create the valid pairs.

## Builder

Assembles an object over several calls, then returns it finished.

**Fits when**
- Construction is really in steps: parts arrive at different times, nest, or depend on each other. Queries, documents, and test data are common cases.
- The same steps produce different outputs, such as HTML and plain text.
- The language has no named or default arguments, and the constructor has many optional parameters.

**Leave it when** the object can be created in one expression.

**Lighter:** named arguments, an options object with defaults, or a dataclass or record with a "copy with changes" operation. For test data, a function that merges overrides into defaults. Moving an existing constructor to an options object changes its signature: update every caller together, or add a new function beside it if outside code uses it.

**Steps**
1. List the steps that all outputs share. If they share none, this is the wrong pattern.
2. Create the builder with one method for each step and a `build()` that validates and returns the product.
3. Check required fields and rules between fields in `build()`, so a half-built object never gets out.
4. If several outputs exist, define the step interface and write one builder for each. The result method belongs to each builder when the products have no common type.
5. If the same sequence is repeated, put it in a function that takes a builder. The original pattern calls this a director. A class is seldom needed.

**Pitfalls**
- A builder used twice can leak parts from the first product into the second, or share one list between both. Copy collections in `build()`, and either reset the builder or make a second call an error.
- Methods that change the builder and return `this` surprise people who branch from a common base. Return a new builder if branching is expected.
- If steps can come in any order, check that the result is the same. If not, enforce the order.
- A missing required step is found at run time, where a constructor would have been checked by the compiler.

**Easily confused:** a fluent interface that only sets options is a verbose options object. Abstract Factory returns finished objects immediately, from a family.

## Prototype

Copies an existing object through a method on that object, so the caller does not need its class.

**Fits when**
- Code has to copy objects that it knows only through an interface.
- Setup is expensive or long, and many objects start from a few configured examples.

**Leave it when** the class is known and creation is cheap. Call the constructor.

**Lighter:** immutable values, which need no copy. For plain data, use the language's copy: `{...x}`, `structuredClone`, `dataclasses.replace`, `copy.deepcopy`. For presets, use a function that returns a new object each time.

**Steps**
1. For every field, decide whether to copy it, share it, or reset it. Identifiers, timestamps, caches, open connections, locks, and listeners usually should not be copied.
2. Add a `clone()` to each class that calls that class's own constructor, or a copy constructor. The parent copies its own private fields.
3. Override `clone()` in every subclass. Without this, a subclass may return an instance of the parent, or lose fields.
4. For presets, keep the originals in a registry that hands out only clones.
5. Test it: change every nested value in the clone, check that the original is the same, and then do the reverse.

**Pitfalls**
- **Shallow copies:** nested lists and objects stay shared. The fault appears later, far from the copy.
- **Private fields and class:** in JavaScript, spread, `Object.assign`, and `structuredClone` lose the class and skip `#private` fields. `structuredClone` throws on functions. A JSON round trip changes dates and drops `undefined`.
- **Cycles:** a simple recursive copy never ends. Keep a map from original to copy, and record each copy before you visit its children. The same map keeps two references to one object pointing to one copy.
- **Links to the outside:** a deep copy of a child that holds its parent can copy the whole tree. Decide where to stop.
- **Constructor effects:** a clone made with a constructor runs its side effects again. A clone that skips the constructor also skips its validation.

**Easily confused:** Memento saves state to put back into the same object. JavaScript's prototype chain is a form of inheritance, and has nothing to do with copying.

## Singleton

A class that allows one instance and gives global access to it. These are two separate decisions, and most code needs only the first.

**Fits when** all of these are true: a second instance would be a fault, the object is stateless or safe to share, and passing it in is not practical. A process-wide logger or a connection pool can qualify.

**Leave it when** the goal is easy access from anywhere, or the object holds data about a user, tenant, or request.

**Lighter:** create one instance at startup and pass it to what needs it. The class stays ordinary, and tests create their own. A dependency injection container can manage this with a singleton lifetime. A module-level value is the short form, and has most of the same risks.

**Steps**
1. Write an ordinary class with its dependencies in the constructor.
2. Create it once where the application starts, and pass it along.
3. If global access is unavoidable, add one accessor that creates it on first use. Offer a way to replace or reset it in tests.
4. To introduce it into existing code, check that no caller relies on a fresh instance: its own counters, settings, or listeners.
5. To remove one, let the constructor take the dependency with the global as its default. Move callers over one at a time, and then remove the default.

**Pitfalls**
- **Request leakage:** on a server, one instance serves every user. A field such as `currentUser` gives one user's data to another, and only under load. Keep request data in parameters or in request-scoped storage.
- **Tests:** state left by one test changes the next, and results depend on the order. The dependency is also invisible in the signature.
- **Concurrency:** two threads can both see an empty field and create two instances. Use the language's safe form, such as a static initializer, an enum in Java, or a lock. With async creation, store the promise before the first `await`. If creation fails, clear it, or every later call gets the same failure.
- **"One" has a scope:** each process, worker, and serverless instance has its own. So does each copy of a package in the dependency tree, or a module loaded in two formats. For one across machines, use a database constraint or a lock service.
- **Configuration:** `getInstance(config)` ignores the config of every call after the first. Set it up once, separately.
- **Lifetime:** nobody owns the shutdown, so connections and timers stay open and tests hang.

**Easily confused:** a Flyweight pool holds many shared immutable objects, one for each distinct value. A class with only static methods is a namespace. Use functions.
