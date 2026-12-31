---
name: organizing-data
description: Improve how code represents and protects its data without changing what the program does. Covers replacing primitives, magic numbers, type codes, and positional arrays with named constants, enums, and types; encapsulating fields and collections; choosing between value and reference objects; simplifying links between classes; and separating domain data from UI. Use whenever the user wants to get rid of magic numbers or strings, replace status or type codes, turn a primitive or tuple into a proper type, stop outside code from mutating a field or list, fix duplicated or stale copies of an object, remove a circular reference between classes, or collapse subclasses that differ only in constants, even if they do not name the technique.
---

# Organizing data

Raw numbers, strings, and arrays carry no meaning and accept any value. These fifteen techniques give data names, types, and an owner that controls changes to it.

Each technique preserves behavior. Before starting, have passing tests that cover the code that reads and writes the data, or write some that capture what it does now. Make one change at a time and run the tests after each. If the `refactoring` skill is available, follow it for the overall process. If it is unclear what is wrong, start with `code-smells`.

Use the lightest form the language and codebase offer. An enum, a union type, a frozen object, a record, or a dataclass often does the job of a class. Follow what the codebase already does.

## Choose a technique

Steps for each are in [references/techniques.md](references/techniques.md). Read the entry before applying one.

| What you see | Use |
|---|---|
| A number or string whose meaning is not obvious | Replace Magic Number with Symbolic Constant |
| A public field that outside code reads and writes | Encapsulate Field |
| A field that needs lazy loading, validation, or overriding within its own class | Self Encapsulate Field |
| A getter that hands out the internal list, or a setter that replaces it | Encapsulate Collection |
| A primitive that has gained rules, formatting, or related data | Replace Data Value with Object |
| An array whose positions mean different things | Replace Array with Object |
| Several copies of one real-world thing that drift apart | Change Value to Reference |
| A small, rarely changing shared object that is awkward to manage | Change Reference to Value |
| A code for a type, status, or role | See [Type codes](#type-codes) |
| Subclasses that differ only in the constants they return | Replace Subclass with Fields |
| Two classes that both need to reach each other | Change Unidirectional Association to Bidirectional |
| Two classes that refer to each other when only one needs to | Change Bidirectional Association to Unidirectional |
| Domain data and rules kept in UI code | Duplicate Observed Data |

### Type codes

A type code is a number or string from a fixed set, such as `1 = admin` or `"paused"`. Choose by how it is used:

1. **It does not affect behavior.** It is only stored, shown, or compared for equality. Use Replace Type Code with Class, which in most modern languages means an enum or union type.
2. **It selects values.** Each code maps to a price, label, or limit. Use the same type with one lookup table.
3. **It selects behavior, and is fixed for the life of the object.** Use Replace Type Code with Subclasses, if the class has no other hierarchy.
4. **It selects behavior, and can change or the class cannot be subclassed.** Use Replace Type Code with State/Strategy.

Options 3 and 4 add a class for each code. They pay off when several methods branch on the same code. For one or two simple conditionals, use option 1 or 2 and keep the conditional.

### Order

When several apply, go from the least to the most invasive: name the constants, then the type codes, then replace primitives and arrays with types, then encapsulate fields and collections, then change links between classes.

## Checks that apply to every technique

- **Stored and transmitted form:** codes and arrays often come from a database, an API, or a file, and other programs read them. Keep the outside form the same and convert at the boundary. Test it with real existing data, including old rows. If the outside form has to change, stop and ask the user, because it needs a migration. If you cannot ask, leave that piece as it is and report it.
- **Values that are not in the list:** find out what happens now with an unknown, null, or differently cased code. A stricter type may throw where the old code fell through to a default. Keep the current result, and report it if it looks wrong. A lookup table can also change the answer: a plain JavaScript object treats `"1"` and `1` as the same key and has inherited keys such as `constructor`. A `Map` does neither.
- **Same value, different meaning:** two occurrences of `30` may have nothing to do with each other. Check each one before replacing it.
- **Equality and identity:** replacing a primitive with an object changes `==`, use as a map or set key, sorting, and serialization. Check each place the value is compared or used as a key.
- **Aliasing:** does any code depend on getting the live object, such as `order.items.push(x)` or a sort in place? Find these before returning a copy, because afterward they fail silently.
- **Timing:** a getter that computes or loads can run at a different moment, or more often, than reading a field.
- **Frameworks:** ORMs, serializers, form libraries, and UI frameworks may need plain fields, a no-argument constructor, or a new object to detect changes.
- **Callers you cannot see:** if the data is part of a public API, including public fields on an exported class, keep the old access working and tell the user.

## Report

Tell the user what each piece of data became, how the stored and public forms were kept the same, and the test results before and after. List anything you left as it was on purpose, and any existing behavior that looks like a bug, such as an unknown code being treated as valid. Do not fix bugs as part of the refactor.

## Source

Based on [Organizing Data](https://refactoring.guru/refactoring/techniques/organizing-data) from Refactoring.Guru.
