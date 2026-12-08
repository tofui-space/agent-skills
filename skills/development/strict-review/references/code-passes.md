# Code mode: passes and evidence

## Contents

- Choosing the passes
- The perspectives
- Evidence a code finding needs
- Running the code
- Pre-existing defects
- Example of one candidate

## Choosing the passes

Always run Caller, Failure path and Omissions.
Add each other perspective when the change touches what it covers.
List in the report which passes ran and which were left out, with the reason.

Each pass reads the whole scope with one question in mind.
A pass that covers every concern at once finds what is easy to see from all of them and misses what only one of them shows.

## The perspectives

### Caller

Take the position of code that calls the changed code.

- For each changed entry point: which inputs are accepted, including empty, zero, negative, maximum, absent and malformed ones?
- What does each caller assume about the result, the errors and the side effects? Open at least one real caller and read it.
- Did a default, a return shape or an error type change for existing callers?

### Failure path

Take the position of an operation that fails halfway.

- For each call that can fail (input and output, network, parsing, allocation, a dependency): what runs next?
- Is state left half-written? Is a resource left open? Is the error reported, or swallowed?
- What happens on retry: is the effect applied twice?

### State and time

Add when the change touches shared state, caching, ordering, concurrency or lifetimes.

- Who else reads or writes this state, and in which order?
- What if two of these run at once, or in the other order?
- Can a stored value outlive the thing it describes?

### Trust boundary

Add when data enters from outside the module, the process or the system.

- Where does outside data first arrive, and where is it first used? Is it validated between those two points?
- Do the checks for who is allowed run before the action, on every path?
- Does anything sensitive reach a log, an error message or a response?

### Contract

Add when the change is visible to other code, other services or stored data.

- Did a signature, a wire format, a configuration key, a schema or a default change?
- Is the old form still accepted where old callers or old data exist?
- Does a migration exist, and can it be reversed?

### Tests as evidence

Add when the change adds or alters tests.

- Does each new test fail when the behavior it covers is broken? A test that cannot fail shows nothing.
- Is the expected value independent of the code under test, or computed by it?
- Do the negative and boundary cases exist where the change's claim is strongest?

A missing test is a finding only when it leaves a named behavior of this change unchecked.

### Omissions

Ask of the change as a whole: what should be here and is not?

- A new failure with no handling.
- A new branch with no test.
- A schema change with no migration.
- A changed contract with no update for those who depend on it.
- Code made dead by the change and left in place.

## Evidence a code finding needs

A candidate becomes a confirmed finding only with all four parts:

1. **Quote and location**: the verbatim lines, with `path:line` at the reference commit. Opened and read in this review, not recalled.
2. **Trigger**: the input, state or sequence that reaches those lines, traced through at least one real caller or shown by running it.
3. **Consequence**: what goes wrong, and for whom.
4. **What should have prevented it and does not**: the guard, type or test that was looked for and is absent or insufficient.

A candidate with parts 1 and 3 but no trigger is unresolved, not confirmed.
Names, comments and types state an intention; only the body states the behavior.
When a finding depends on a definition that was not opened, open it or drop the finding.

A statement that something is absent needs a search that could have found it: the right paths, the right file types, and every plausible spelling.
Report "searched and not found" with what was searched; do not report "does not exist".

## Running the code

Running is the strongest evidence and is allowed when it changes no tracked file: the project's tests, or a short script in a scratch directory that calls the changed code.
Say what was run and show the output.
When nothing could be run, say so in the report's basis; findings then rest on reading alone.

## Pre-existing defects

A defect that was present before the change is recorded with `pre_existing` set, and goes in its own section of the report.
It moves to the main findings only when the change depends on it for correctness, or makes it reachable or worse.
Do not drop it: the record needs it, and the next change to that file will meet it.

## Example of one candidate

```text
Candidate from the Caller pass
Root cause:  The fee function accepts a day count from the request without a range check.
Quote:       def late_fee(days): return days * RATE        (src/loans/fees.py:14)
Trigger:     POST /returns with "days_late": -3 reaches late_fee through
             record_return (src/loans/returns.py:41); no check on the way.
Consequence: A negative fee is stored and credited to the borrower.
Should have prevented it: the request schema (src/api/schemas.py:22) types
             days_late as an integer with no minimum.
Class:       unvalidated-input-at-boundary
```
