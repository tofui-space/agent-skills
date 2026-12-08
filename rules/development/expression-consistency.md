---
paths:
  - "**/*.{py,pyi,ts,tsx,mts,cts,js,jsx,mjs,cjs,rs,go,cs,kt,kts,java,c,cc,cpp,cxx,ixx,cppm,inl,ipp,h,hh,hpp,hxx}"
---

# Expression consistency

This rule governs how code says things: the names of functions, methods, variables, types and modules, and the mechanism chosen for a recurring concern, such as how an error is signalled, where a log line goes, or how data is read and written.

Inconsistent expression rarely fails a test or causes a bug.
Its cost is that every reader and caller has to learn two ways of doing one thing, ask whether the difference means something, and choose one on every use.
Generated code drifts this way easily, because each piece is written against the file in view rather than against the codebase.

These are defaults, not a complete code of practice.
When two of them pull in different directions, or following a convention would cause a defect (see "When consistency gives way"), state the trade-off and choose; do not hide the choice.
An explicit user instruction wins over this rule.

## Contents

- Before writing
- Vocabulary
- Mechanisms
- When the codebase disagrees with itself
- When there is no convention yet
- When consistency gives way
- Making it mechanical
- In review

## Before writing

* Before naming something, or choosing how to handle a recurring concern, find how the codebase already does it.
  Look at the nearest code of the same kind first (the same module, the same layer), then search the rest of the codebase for the verbs, calls and imports involved.
  The file in view is not enough: the convention is often set elsewhere.
* Use what you find, at the layer you are writing in, even when only one place does it that way.

## Vocabulary

* One verb per meaning, and one meaning per verb.
  When the codebase gives `assert`, `check`, `ensure` and `validate` different meanings (throws, returns a boolean, makes a state true, returns a list of problems), keep those meanings.
  When it uses only one of them for a meaning, use that one.
* The same holds for other recurring pairs: `define` and `declare`, `create` and `make`, `get` and `fetch`, `remove` and `delete`.
* One shape per kind of accessor.
  `getUser` beside `orderOf` makes the reader ask whether the two differ.
* A name visible beyond one function (an exported symbol, a type, a domain term) is not reused for another thing.
* Use the domain word the codebase already uses; do not introduce a synonym for an existing concept.

## Mechanisms

For each recurring concern, use the mechanism the layer already uses:

* **Errors**: throwing or returning an error value, and which error types.
* **Logging**: the project's logger or the console, and what each level means.
* **Data access**: the framework's or the project's wrapper, or the underlying table, client or query builder.
* **Configuration**: the project's accessor, or reading the environment directly.
* **Time, randomness and identifiers**: the project's clock, random source or ID generator, or the platform call.
* **Validation**: the project's schema library or parser, or hand-written checks.

A different mechanism is right when the situation differs in a way the existing one does not serve: a boundary layer, a hot path, a library that has no access to the application's logger.
Say why in a comment at that place, so that the difference reads as intended.

## When the codebase disagrees with itself

* When the codebase has two ways for one concern, follow the one used by the nearest code of the same layer.
* Tell the user about the split, with one example of each, and say which one the new code follows.
* Do not unify the existing code unasked.
  That is a separate change, with its own review.

## When there is no convention yet

* When nothing in the codebase handles the concern yet, choose the platform's or the framework's idiom.
* Say in the summary of the change that it sets a convention, so that the next change follows it.
  When the project has a conventions document, propose adding the convention there.

## When consistency gives way

* Prefer the existing convention over a locally better choice.
  A second way of doing one thing costs every later reader more than the gain in one place.
* Do not follow a convention into a defect.
  When following it would cause a bug, a security problem or a broken contract, write the correct code and tell the user that the convention itself needs a decision.
* A convention does not override what a name must say. Do not copy a role noun that names no operation (`Manager`, `Handler`, `Helper`) or a pattern name whose pattern is absent, unless the framework itself defines that role; name the new code for what it does, and report the convention.
* Do not rename or restructure existing code for consistency unless the task asks for it.
* On a published surface (a framework, a library, an SDK, a public API), hold to the established pattern even when another would be better in isolation.
  Every caller pays for a second pattern for as long as it exists.

## Making it mechanical

When a tool can check a convention, propose the check instead of relying on this text: a lint rule against the console, a restricted import for the raw table, a naming-convention rule, an architecture test.
A convention that a machine enforces does not drift.

## In review

* A departure from the name or mechanism that the nearest code of the same layer uses for a concern is a finding.
  Show the evidence: the search, and how many places in that layer use each form.
  A form used in only one place is not established enough to raise a finding.
  When the layer itself uses two forms, the change is not departing: report the split as below.
* Its severity is low; medium when it sits on a published surface, or will mislead the next change into the wrong form.
  It does not block work on its own.
* A split that existed before the change is not the change's fault.
  Report it once, apart from the change's findings.
