# Organizing data: techniques

Run the tests after each step that changes working code.

## Contents

- **Names and access:** [Replace Magic Number with Symbolic Constant](#replace-magic-number-with-symbolic-constant), [Encapsulate Field](#encapsulate-field), [Self Encapsulate Field](#self-encapsulate-field), [Encapsulate Collection](#encapsulate-collection)
- **Primitives and objects:** [Replace Data Value with Object](#replace-data-value-with-object), [Replace Array with Object](#replace-array-with-object), [Change Value to Reference](#change-value-to-reference), [Change Reference to Value](#change-reference-to-value)
- **Type codes:** [Replace Type Code with Class](#replace-type-code-with-class), [Replace Type Code with Subclasses](#replace-type-code-with-subclasses), [Replace Type Code with State/Strategy](#replace-type-code-with-statestrategy), [Replace Subclass with Fields](#replace-subclass-with-fields)
- **Links between classes:** [Change Unidirectional Association to Bidirectional](#change-unidirectional-association-to-bidirectional), [Change Bidirectional Association to Unidirectional](#change-bidirectional-association-to-unidirectional), [Duplicate Observed Data](#duplicate-observed-data)

## Replace Magic Number with Symbolic Constant

1. Declare a constant named for the meaning and not the value: `TRIAL_DAYS`, not `THIRTY`. Include the unit if there is one.
2. Find every occurrence of the literal, including derived ones such as `29` or `30 * 24`.
3. Replace an occurrence only if it has this meaning. Give other meanings their own constants, even when the values match today.

Leave a literal alone when its meaning is obvious, such as `0` as a starting index or `/ 2` for a half. If it is the size of a collection, use the collection's length. If it is a type code, use one of the type code techniques.

## Encapsulate Field

1. Create a getter, and a setter only if outside code writes the field.
2. Replace every outside read and write with the accessors.
3. Make the field private.
4. Look at what callers do with the value. Logic repeated around the accessor may belong in the class.

In languages with properties, such as Python, C#, Kotlin, Ruby, and JavaScript, a plain public field can become a property later without changing callers. Encapsulate it when there is a rule to enforce, not in advance. Direct access can also be right for simple data carriers and for hot code where a profile shows the accessor matters.

## Self Encapsulate Field

Use accessors even inside the class, so that reading can load lazily, writing can validate, and subclasses can override either one.

1. Create a getter, and a setter if needed, with the narrowest visibility that works.
2. Replace direct uses inside the class with the accessors.
3. Decide what the constructor should do. If the setter validates or has side effects, setting the field directly there may be what keeps the current behavior.

Direct access is simpler to read. Do this only when one of those needs exists, or as a step toward another technique.

## Encapsulate Collection

1. Make sure the field starts as an empty collection and is never null, unless callers tell the two apart or stored data already contains null.
2. Add methods to add and remove elements, named for the domain: `enroll(student)`.
3. Find code that changes the collection through the getter, including in-place sorts, `splice`, and passing it to a function that changes it. Change each one to use the new methods. If an in-place sort changes the order that later code sees, that is existing behavior: keep it, or ask before removing it.
4. Find callers of the setter. Use the new methods, or keep one method that replaces all the contents, named to say so. It should copy what it is given, so the caller does not keep a live reference.
5. Make the getter return a read-only view or a copy. A view stays up to date and costs nothing. A copy is a snapshot, and costs time on every call for a large collection. Check which one callers need, for example when they remove items while looping. Where the language has no read-only view, freeze the copy so that an attempt to change it fails loudly.
6. Look for logic in callers that belongs with the collection, such as totals and filters.

A read-only collection does not protect the elements inside it.

## Replace Data Value with Object

1. If the class uses the field directly in many places, use Self Encapsulate Field first.
2. Create a type that takes the raw value in its constructor and exposes it. Make it immutable, with no setters.
3. Change the field to the new type. Keep the original getter and setter working with the raw value: the getter unwraps it, and the setter creates a new object.
4. Define equality by value if the language does not provide it.
5. Move the rules, formatting, and parsing for the value into the type.
6. Change callers to use the type directly where that helps, and convert at the boundaries.

Validation in the constructor is new behavior if bad values were accepted before. Leave it out, or ask.

If copies of the object must stay in step because the data changes, continue with Change Value to Reference. Dates, money, and ranges do not need that. They work best as values.

## Replace Array with Object

1. Write down what each position means. Check real data for short arrays, nulls in the middle, and extra positions. Converting back must give the same array, including its length.
2. Create a type with one named field for each position, plus conversions from and to the array.
3. Create the object where the array was created, and replace each indexed access with the named field. Look for destructuring, `length` checks, loops, spreads, and joins over the array too.
4. Convert back to an array only where outside code needs one.
5. Delete the array when nothing uses it.

An array of many items of the same kind is a real collection. Leave it alone.

## Change Value to Reference

Use this when one real-world thing, such as a customer, must be one object, so that a change is visible everywhere.

1. Replace direct construction with a factory method.
2. Decide what holds the shared objects: a repository, a registry, or an existing owner. Avoid a global if an owner exists.
3. Decide whether objects are loaded in advance or on demand, and what happens when one is not found.
4. Make the factory return the shared object for an identifier. Name it for that, such as `Customer.find(id)`.
5. Check for code that changed its own copy on purpose. That change will now reach everyone.

Also decide how long shared objects live. On a server, they must not leak between requests or users.

Opposite: Change Reference to Value.

## Change Reference to Value

Use this when an object is small, rarely changes, and is not worth looking up and managing.

1. Check that it can be immutable. If it has to change and others must see the change, keep the reference.
2. Remove setters and other methods that change it. Code that changed it now creates a new object and stores that.
3. Define equality, and the hash if the language has one, by value.
4. Replace the factory or registry with a plain constructor if nothing else needs it.

Opposite: Change Value to Reference.

## Replace Type Code with Class

1. Create an enum, union type, or class named for what the code represents, with one member for each value. Keep the raw code on each member.
2. Add one conversion from the raw code, and decide there what happens with an unknown value. Match what happens now.
3. Change the field to the new type. Convert on the way in and on the way out, so the stored form does not change.
4. Replace each use of a raw code with the member.
5. Remove the old constants when nothing uses them.
6. If each code maps to values such as a label or a rate, put them on the member or in one lookup table.

## Replace Type Code with Subclasses

Use this when the code selects behavior, never changes for an object, and the class has no other hierarchy.

1. Put the code behind a getter with Self Encapsulate Field.
2. Replace the constructor with a factory method that chooses the subclass. This should be the only conditional on the code that remains.
3. Create a subclass for each value. Each one returns its own code from the getter. Decide what an unknown code creates.
4. Remove the field from the parent and make the getter abstract.
5. Move the behavior and fields for each code into its subclass, and replace the conditionals with overridden methods.

Look for places that create the object without the factory: ORMs, deserializers, copy methods, and tests.

Opposite: Replace Subclass with Fields.

## Replace Type Code with State/Strategy

Use this when the code selects behavior and can change, or when the class cannot be subclassed.

1. Put the code behind a getter with Self Encapsulate Field.
2. Create a base type for the code, with a getter for the raw value. Call it a state if the code describes the whole condition of the object, such as an order's status. Call it a strategy if it only selects an algorithm. The structure is the same. If `design-patterns` is available, it has Ruby and TypeScript examples of both, including lighter forms without classes.
3. Create an implementation for each value.
4. Add a factory that turns a raw code into its implementation. This should be the only conditional on the code that remains.
5. Store the state object in the original class. The setter for the code gets the matching object from the factory.
6. Move the behavior for each code into its implementation, and replace the conditionals with calls to it.

If the states have no data of their own, share one instance of each. Keep any rules about which changes are allowed exactly as they are, including the absence of rules.

## Replace Subclass with Fields

Use this when subclasses differ only in the constants they return.

1. Replace direct construction of the subclasses with factory methods on the parent.
2. Add a field to the parent for each constant, set by its constructor.
3. Have each subclass constructor pass its constants to the parent.
4. Make the parent's methods return the fields, and remove the overrides.
5. Move anything else the subclass constructors do into the factory methods, and have those create the parent directly.
6. Find type checks such as `instanceof`, and stored class names. Replace them with a field.
7. Delete the subclasses.

Opposite: Replace Type Code with Subclasses.

## Change Unidirectional Association to Bidirectional

Two-way links are harder to keep correct and tie the classes together. First check whether the reverse direction can be computed, queried, or passed as a parameter. Add a stored link only if it cannot.

1. Add the field for the reverse link.
2. Choose one class to control the link, usually the "one" side of a one-to-many or the side that owns the other.
3. On the other class, add a helper that only sets its side. Name it so that nobody calls it by accident.
4. Have the controlling class's methods update both sides, including removing the link from the previous partner.
5. Make any existing methods on the other class call the controlling one.
6. Check serialization, deep copies, equality, and logging for infinite loops.

Opposite: Change Bidirectional Association to Unidirectional.

## Change Bidirectional Association to Unidirectional

1. Find every use of the link you want to remove. Continue only if it is unused, or if each use can get the object another way: as a parameter, from a query, or from an object it already has.
2. Replace each use.
3. Remove the code that sets the link, then the field.
4. Check that nothing relied on the link for cleanup, cascading deletes, or serialization.

Opposite: Change Unidirectional Association to Bidirectional.

## Duplicate Observed Data

The aim is to move domain data and rules out of UI code. The original form keeps a copy in both places and synchronizes them with an observer. Prefer one source of truth when the framework allows it: keep the data in a domain object or store, and have the UI read from it.

1. List the data and rules in the UI class that would still exist without a screen.
2. Put that data behind accessors in the UI class with Self Encapsulate Field.
3. Create the domain object, and move the data and rules into it.
4. Connect the UI in the way the framework expects: state, a store, data binding, or signals. If there is none, let the UI subscribe to the domain object and refresh when it changes.
5. Send user input to the domain object, and let the UI update from it.
6. If both sides do keep a copy, make sure that an update from one does not trigger an endless loop, and remove the subscription when the UI goes away.

Keep state that belongs only to the screen, such as an open menu or half-typed input, in the UI. In a server-rendered application, objects do not live between requests, so separate the domain logic and skip the observer.
