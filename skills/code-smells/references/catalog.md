# Code smell catalog

Each entry covers how to recognize the smell, what usually causes it, which refactoring treats it, and when to leave it alone. "Leave it when" appears only where there is a known exception.

## Contents

- [Bloaters](#bloaters): Long Method, Large Class, Primitive Obsession, Long Parameter List, Data Clumps
- [Object-orientation abusers](#object-orientation-abusers): Switch Statements, Temporary Field, Refused Bequest, Alternative Classes with Different Interfaces
- [Change preventers](#change-preventers): Divergent Change, Shotgun Surgery, Parallel Inheritance Hierarchies
- [Dispensables](#dispensables): Comments, Duplicate Code, Lazy Class, Data Class, Dead Code, Speculative Generality
- [Couplers](#couplers): Feature Envy, Inappropriate Intimacy, Message Chains, Middle Man
- [Other](#other): Incomplete Library Class

## Bloaters

Code that has grown too large to work with comfortably, usually bit by bit.

### Long Method

- **Signs:** more than about 10 lines; comments, loops, or conditionals that mark off separate jobs.
- **Cause:** adding a line is easier than adding a method.
- **Treatment:**
  - Default: Extract Method
  - Local variables or parameters block the extraction: Replace Temp with Query, Introduce Parameter Object, or Preserve Whole Object
  - Still blocked: Replace Method with Method Object
  - A complex conditional: Decompose Conditional
  - A loop: Extract Method on the loop
- **Note:** the cost of extra method calls is rarely measurable. Do not keep a method long for speed without a profile.

### Large Class

- **Signs:** many fields, methods, or lines.
- **Cause:** adding to an existing class is easier than creating one.
- **Treatment:**
  - Some behavior forms its own component: Extract Class
  - Some behavior is rarely used or has variants: Extract Subclass
  - Clients need only a known set of operations: Extract Interface
  - A UI class holds domain data and logic: move them to a domain object, with Duplicate Observed Data if both sides need a copy

### Primitive Obsession

- **Signs:** primitives for concepts such as currency, ranges, or phone numbers; constants that encode roles or types; string keys that simulate fields.
- **Cause:** a primitive field is quicker to add than a type.
- **Treatment:**
  - Related primitive fields: Replace Data Value with Object, and move their behavior into it
  - Primitives passed as parameters: Introduce Parameter Object or Preserve Whole Object
  - Type codes: Replace Type Code with Class, with Subclasses, or with State/Strategy. Where the language allows it, an enum or union type with a lookup table is often enough.
  - Arrays holding mixed values: Replace Array with Object

### Long Parameter List

- **Signs:** more than 3 or 4 parameters.
- **Cause:** several algorithms merged into one method, or object creation moved out to the caller.
- **Treatment:**
  - An argument is the result of a call the method could make itself: Replace Parameter with Method Call
  - Several arguments come from one object: Preserve Whole Object
  - Arguments come from different sources: Introduce Parameter Object
- **Leave it when:** removing a parameter would create an unwanted dependency between classes.

### Data Clumps

- **Signs:** the same group of values in several places, such as connection settings. Test: remove one value. If the rest stop making sense, they belong together.
- **Cause:** weak structure or copy-paste.
- **Treatment:**
  - The group is fields of a class: Extract Class
  - The group is passed as parameters: Introduce Parameter Object
  - Part of the group is passed onward: Preserve Whole Object
  - Afterward: move code that works on the group into the new type
- **Leave it when:** passing the whole object would create an unwanted dependency between classes.

## Object-orientation abusers

Object-oriented features applied partly or wrongly.

### Switch Statements

- **Signs:** a complex `switch` or a long run of `if` statements, especially when the same decision appears in several places.
- **Cause:** each new case has to be added to every copy.
- **Treatment:**
  - The switch is in the wrong class: Extract Method, then Move Method
  - It switches on a type code: Replace Type Code with Subclasses or with State/Strategy
  - A suitable hierarchy exists: Replace Conditional with Polymorphism
  - Each case only selects a value: use a lookup table
  - A few cases that call one method with different arguments: Replace Parameter with Explicit Methods
  - One case is null: Introduce Null Object
- **Leave it when:** the cases do simple things, or a factory uses the switch to choose which class to create.

### Temporary Field

- **Signs:** fields that have a value only in certain circumstances.
- **Cause:** fields used to feed one algorithm and avoid a long parameter list.
- **Treatment:**
  - Used within a single method: make it a local variable, or a value returned by an extracted method
  - Move the fields and the code that uses them: Extract Class or Replace Method with Method Object
  - Checks for whether the field is set: Introduce Null Object

### Refused Bequest

- **Signs:** a subclass uses only part of what it inherits, or overrides methods to throw.
- **Cause:** inheritance used only to reuse code between unrelated things.
- **Treatment:**
  - The "is a" relationship is false: Replace Inheritance with Delegation
  - The relationship is real: Extract Superclass holding only what both need

### Alternative Classes with Different Interfaces

- **Signs:** two classes do the same job under different method names.
- **Cause:** the second author did not know the first class existed.
- **Treatment:**
  - Align names: Rename Method
  - Align signatures and behavior: Move Method, Add Parameter, Parameterize Method
  - Only part overlaps: Extract Superclass
  - Afterward: delete the redundant class if you can
- **Leave it when:** the classes belong to separate libraries you do not control.

## Change preventers

One change forces many others.

### Divergent Change

- **Signs:** one class is edited for many unrelated reasons. It is the opposite of Shotgun Surgery.
- **Cause:** several responsibilities in one class, or copy-paste.
- **Treatment:**
  - Split the responsibilities: Extract Class
  - Several classes share behavior: Extract Superclass or Extract Subclass

### Shotgun Surgery

- **Signs:** one change needs small edits in many classes.
- **Cause:** one responsibility spread across classes, sometimes by overdoing the cure for Divergent Change.
- **Treatment:**
  - Gather the behavior in one class, new if necessary: Move Method and Move Field
  - Classes left almost empty: Inline Class

### Parallel Inheritance Hierarchies

- **Signs:** a subclass in one hierarchy always needs a partner in another.
- **Cause:** two hierarchies that were manageable when small.
- **Treatment:** make instances of one hierarchy refer to instances of the other, then remove the redundant hierarchy with Move Method and Move Field.
- **Leave it when:** merging gives an uglier design. Revert and accept the parallel structure.

## Dispensables

Code whose removal would be an improvement.

### Comments

- **Signs:** a method full of comments that explain what it does.
- **Cause:** the code is not clear enough on its own.
- **Treatment:**
  - Explains a complex expression: Extract Variable
  - Explains a section: Extract Method, named after the comment
  - Explains a method: Rename Method
  - States a condition that must hold: Introduce Assertion
- **Leave it when:** the comment says why something is done, or explains an algorithm that could not be made simpler.

### Duplicate Code

- **Signs:** near-identical fragments, or different-looking code that does the same job.
- **Cause:** parallel work, deadlines, or copy-paste.
- **Treatment:**
  - Same class: Extract Method
  - Sibling subclasses: Extract Method, then Pull Up Method, with Pull Up Field for the fields it uses
  - Sibling constructors: Pull Up Constructor Body
  - Similar but not identical in siblings: Form Template Method
  - Same result by different algorithms: Substitute Algorithm
  - Unrelated classes: Extract Superclass, or Extract Class if inheritance does not fit
  - Several conditions with the same result: Consolidate Conditional Expression, then Extract Method
  - The same code in every branch: Consolidate Duplicate Conditional Fragments
- **Leave it when:** merging makes the code harder to follow, or there are only two occurrences and the shared idea is not clear yet. Fragments that match by coincidence and change for different reasons are not duplicates.

### Lazy Class

- **Signs:** a class that does too little to be worth understanding and maintaining.
- **Cause:** earlier refactoring shrank it, or it was built for work that never came.
- **Treatment:**
  - Default: Inline Class
  - A subclass or superclass with little in it: Collapse Hierarchy
- **Leave it when:** it deliberately marks a planned extension and clarity is worth the extra class.

### Data Class

- **Signs:** only fields and accessors, while other classes hold the logic for its data.
- **Cause:** normal for a new class. It becomes a smell when behavior never moves in.
- **Treatment:**
  - Public fields: Encapsulate Field
  - Exposed collections: Encapsulate Collection
  - Logic in client code: Extract Method and Move Method into the class
  - Accessors no longer needed: Remove Setting Method and Hide Method
- **Leave it when:** the type exists to carry data across a boundary, such as a DTO, an API payload, or an immutable record, or the codebase deliberately keeps data and functions apart.

### Dead Code

- **Signs:** a variable, parameter, field, method, class, or branch that nothing reaches.
- **Cause:** requirements changed and nobody cleaned up.
- **Treatment:**
  - Default: delete it. Version control keeps the history.
  - An unneeded class: Inline Class or Collapse Hierarchy
  - An unneeded parameter: Remove Parameter

### Speculative Generality

- **Signs:** classes, methods, fields, or parameters that exist "just in case". If the code was once used and no longer is, report it as Dead Code.
- **Cause:** support for a feature that never arrived.
- **Treatment:**
  - Unused abstract class: Collapse Hierarchy
  - Pointless delegation: Inline Class
  - Unused method: Inline Method
  - Unused parameter: Remove Parameter
  - Unused field: delete it
- **Leave it when:** it is part of a framework or library whose users need it, or tests rely on it.

## Couplers

Classes that depend on each other too much, or delegate too much to avoid doing so.

### Feature Envy

- **Signs:** a method uses another object's data more than its own.
- **Cause:** often, fields moved to a new class and the operations stayed behind.
- **Treatment:** keep together what changes together.
  - The whole method belongs elsewhere: Move Method
  - Only part of it does: Extract Method, then Move Method
  - It uses several classes: move it to the one that holds most of the data, or split it
- **Leave it when:** behavior is kept apart on purpose so it can be swapped, as in Strategy or Visitor.

### Inappropriate Intimacy

- **Signs:** one class uses another's internal fields or methods.
- **Cause:** classes that grew up together without a clear boundary.
- **Treatment:**
  - The internals belong with the class that uses them: Move Method and Move Field
  - Both classes need them: Extract Class, with Hide Delegate
  - The classes depend on each other: Change Bidirectional Association to Unidirectional
  - A subclass knows too much about its parent: Replace Inheritance with Delegation

### Message Chains

- **Signs:** `a.b().c().d()`, where the caller walks through the object structure.
- **Cause:** callers depend on how objects are connected, so changing a connection breaks them.
- **Treatment:**
  - Default: Hide Delegate
  - The caller wants one result from the end of the chain: Extract Method, then Move Method to the start of the chain
- **Leave it when:** hiding the chain would create a Middle Man. Fluent APIs, builders, and collection pipelines are not message chains, because each call works on the same abstraction.

### Middle Man

- **Signs:** most of a class's methods only forward to another class.
- **Cause:** overdoing the cure for Message Chains, or useful work gradually moving out.
- **Treatment:** Remove Middle Man.
- **Leave it when:** it prevents a dependency between classes, or it is a deliberate Proxy, Decorator, or similar pattern.

## Other

### Incomplete Library Class

- **Signs:** a library you cannot change lacks something you need.
- **Cause:** its author did not provide the feature or declined to.
- **Treatment:**
  - One or two methods: Introduce Foreign Method
  - Many additions: Introduce Local Extension
- **Leave it when:** extending the library means reworking a lot of existing code. Check for a newer version first.
