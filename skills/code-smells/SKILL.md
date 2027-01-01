---
name: code-smells
description: Find and diagnose code smells, then name the refactoring that treats each one. Reports findings without editing code. Use whenever the user asks what is wrong with some code, why it is hard to change, whether it is well structured, or where the technical debt is; asks for a health check of existing code; asks what to refactor first; or names a smell such as long method, god class, duplicate code, feature envy, primitive obsession, shotgun surgery, or dead code. To review a diff, branch, or pull request, use the design-review skill. For carrying out a refactor, use the refactoring skill.
---

# Code smells

A code smell is a sign that the structure of working code will make it hard to understand or change. A smell is a reason to look closer. It is not proof of a problem, and it is not a bug.

This skill diagnoses. Do not edit code unless the user asks for the fixes too.

## 1. Set the scope

Use the files, module, or diff the user named. If they named none, use the current diff. If there is no diff, ask which area matters to them. For a large codebase, start with the files that change most often, because smells cost the most there:

```bash
git log --since="6 months ago" --name-only --format= | grep . | sort | uniq -c | sort -rn | head -20
```

Skip generated code, vendored code, and migrations that have already run.

## 2. Look for symptoms

Read the code and its callers. Many smells are invisible in a single file.

| Symptom | Likely smell |
|---|---|
| Method over about 10 lines, or with comments marking its sections | Long Method |
| Class with many fields, methods, or lines | Large Class |
| Strings, numbers, or constants standing in for a concept such as money or a role | Primitive Obsession |
| More than 3 or 4 parameters | Long Parameter List |
| The same group of values travelling together | Data Clumps |
| The same `switch` or `if` chain on a type, in several places | Switch Statements |
| Fields that are empty except during one operation | Temporary Field |
| Subclass that ignores or disables what it inherits | Refused Bequest |
| Two classes doing the same job under different method names | Alternative Classes with Different Interfaces |
| One class edited for many unrelated reasons | Divergent Change |
| One change requiring small edits in many classes | Shotgun Surgery |
| Adding a subclass here forces adding one there | Parallel Inheritance Hierarchies |
| Comments explaining what the code does | Comments |
| Fragments that look alike, or look different and do the same job | Duplicate Code |
| Class that does too little to justify itself | Lazy Class |
| Class with only fields and accessors, whose logic lives in its callers | Data Class |
| Unused variable, parameter, method, class, or unreachable branch | Dead Code |
| Abstraction, hook, or parameter for a need that never arrived | Speculative Generality |
| Method that uses another object's data more than its own | Feature Envy |
| Classes reaching into each other's internals | Inappropriate Intimacy |
| `a.b().c().d()` | Message Chains |
| Class whose methods mostly forward to another class | Middle Man |
| Workarounds for a read-only library that lacks something | Incomplete Library Class |

The numbers prompt a question. They are not limits. A 30-line method that reads clearly from top to bottom can be fine.

## 3. Confirm each candidate

Open [references/catalog.md](references/catalog.md) and read the entry for each candidate. Keep a finding only if you can answer all three:

1. **Evidence:** which lines show it? For Dead Code and Speculative Generality, search for usages first, including tests, reflection, configuration, templates, and public API consumers. For Divergent Change and Shotgun Surgery, check the git history for changes that show the pattern. Without history, judge from the code and say so in the report.
2. **Cost:** what does it make harder, or what future change would it get in the way of? If you cannot name one, drop it.
3. **Exceptions:** does the "Leave it when" line apply? If so, drop it.

The catalog comes from object-oriented design. In functional or component-based code, translate the idea: "class" can mean module, component, or hook, and "polymorphism" can mean a lookup table or a discriminated union. Follow the conventions of the codebase, and do not recommend adding classes to code that does not use them. A codebase's own documented conventions win over the catalog.

Several smells often share one cause. Long Parameter List, Data Clumps, and Primitive Obsession together may mean one missing type. Report the cause once and list the symptoms under it. Merge findings only when one treatment fixes them all.

## 4. Report

Order findings by cost, considering how often the code changes if you can tell. Lead with the one to fix first. A smell that is causing a live bug goes to the top. Report the findings that matter and stop. A long list of minor smells hides the important ones.

For each finding:

```markdown
### 1. <Smell>: <what is wrong, in one line>
- **Where:** path/to/file.ts:42-88
- **Also causes:** <other smells this one explains, if any>
- **Cost:** <the change or reading task this makes harder>
- **Treatment:** <named refactoring>, applied to <specific code>
- **Size:** small (one file, callers unaffected or few) | medium (several files) | large (needs its own plan)
```

Then add:

- **Considered and left alone:** candidates you dropped and why, one line each: an exception applies, the cost is too low, or another finding covers it
- **Bugs noticed:** any actual defects. If a smell causes one, describe the defect here and link the two. Fixing it changes behavior, so it is a bug fix with its own failing test, separate from the refactoring

If the code is in good shape, say so. Do not invent findings to fill the report.

## 5. Fix, if asked

Use the `refactoring` skill if it is available. Treat one finding at a time, in small steps, with tests passing after each.

Watch for treatments that overshoot into the opposite smell:

- Divergent Change and Shotgun Surgery: splitting too far scatters one responsibility.
- Message Chains and Middle Man: hiding every delegate leaves a class that only forwards.
- Large Class and Lazy Class: extracting too much leaves classes with nothing to do.

## Source

Based on [Code Smells](https://refactoring.guru/refactoring/smells) from Refactoring.Guru.
