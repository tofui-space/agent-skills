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
Add each other perspective when the change adds or alters what it covers, as stated under its heading; the mere presence of such code in a file is not enough.
List in the report which passes ran and which were left out, with the reason.

Each pass reads the whole scope with one question in mind.
A pass that covers every concern at once finds what is easy to see from all of them and misses what only one of them shows.

**Small scope.** When the change is under about 200 changed lines, run the three passes above and at most two others: those where the change is most likely to be wrong.
When step 1 listed a removed, skipped or weakened test, Tests as evidence takes one of the two places. When the change adds an entry point that callers outside the process reach, Trust boundary takes one.
List the rest as not run, with the reason "small scope".
More passes over a few lines repeat one reading, and in one context they cannot be told apart.

**Names for the record.** Record the passes that ran under these names, in the order they ran: `caller`, `failure-path`, `state-and-time`, `trust-boundary`, `contract`, `tests-as-evidence`, `omissions`, then `targeted`, `sweep` and `refute`.
A finding's `found_by` is `independent:<name>` for a pass of step 4; when several passes returned it, list each.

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

Add when the change adds or alters reads or writes of state that another caller can reach at the same time or later: shared memory, a cache, a file, a database row, a clock.

- Who else reads or writes this state, and in which order?
- What if two of these run at once, or in the other order?
- Can a stored value outlive the thing it describes?

### Trust boundary

Add when the change adds or alters the first code that handles data from outside the process, or a check of who is allowed.

- Where does outside data first arrive, and where is it first used? Is it validated between those two points?
- Do the checks for who is allowed run before the action, on every path?
- Does anything sensitive reach a log, an error message or a response?

### Contract

Add when the change alters a signature, a wire format, a configuration key, a schema or a default that other code or stored data depends on.

- What exactly changed, and who depends on the old form?
- Is the old form still accepted where old callers or old data exist?
- Does a migration exist, and can it be reversed?

### Tests as evidence

Add when the change adds, alters or removes tests.

- Does each new test fail when the behavior it covers is broken? A test that cannot fail shows nothing.
- Is the expected value independent of the code under test, or computed by it? Is the code under test itself replaced by a stand-in?
- Do the negative and boundary cases exist where the change's claim is strongest?
- Did the change remove, skip or weaken a test that existed at the base? Step 1 lists them.

A missing test is a finding only when it leaves a named behavior of this change unchecked.
A removed or weakened test goes into the "Not prevented by" line of the finding whose behavior it no longer checks. It is a finding of its own only when no such finding exists and it leaves a named behavior unchecked.

### Omissions

Ask of the change as a whole: what should be here and is not?

- A new failure with no handling.
- A new branch with no test.
- A schema change with no migration.
- A changed contract with no update for those who depend on it.
- Code made dead by the change and left in place.

## Evidence a code finding needs

A candidate becomes a confirmed finding only with all four parts:

1. **Quote and location**: the verbatim lines, with `path:line` (or `path:first-last`) at the reference commit. Opened and read in this review, not recalled. For a missing test or guard, quote the code it should cover.
2. **Trigger**: the input, state or sequence that reaches those lines, traced through at least one real caller or shown by running it.
3. **Consequence**: what goes wrong, and for whom.
4. **Not prevented by**: the guard, type or test that was looked for and is absent or insufficient, with the search that looked for it.

A candidate with parts 1 and 3 but no trigger is unresolved, not confirmed.
A path that no input reaches at this commit (a flag that is off, a branch no caller takes) can be shown by injecting the failure in a scratch copy. The finding is then confirmed with that limit stated in the trigger, and its severity follows from reachability.
A stub that stands in for an outside service does not make a failure unreachable when the service's documented contract includes that failure. The real service reaches it; the trigger names the contract.
Names, comments and types state an intention; only the body states the behavior.
When a finding depends on a definition that was not opened, open it or drop the finding.

A statement that something is absent needs a search that could have found it: the right paths, the right file types, and every plausible spelling.
Report "searched and not found" with what was searched; do not report "does not exist".

## Running the code

Running is the strongest evidence and is allowed when it leaves the working tree as it was: the project's tests, or a short script in a scratch directory that calls the changed code.
Say what was run and show the output.
When nothing could be run, say so in the report's basis; findings then rest on reading alone.

## Pre-existing defects

A defect that was present at the base of the change is recorded with `pre_existing` set, and goes in its own section of the report.
It moves to the main findings only when the change depends on it for correctness, or makes it reachable or worse.
Do not drop it: the record needs it, and the next change to that file will meet it.
A review of a module at one commit, with no change, has no pre-existing findings; leave the flag out.

## Example of one candidate

This shows the full form, written once for a candidate that survives step 7. During a pass, a note of the quote, its location and one line is enough.

```text
Candidate from the Contract pass
Root cause:  The change makes ";" the default separator of export_rows, while
             a caller that passes no separator still reads the file with ",".
Quote:       def export_rows(rows, path, sep=";"):     (src/reports/export.py:12)
Trigger:     nightly_dump calls export_rows(rows, path) with no separator
             (src/jobs/dump.py:30); load_rows splits each line on ","
             (src/jobs/load.py:8).
Consequence: Every nightly file loads as one field per line; the import job
             stores the whole line in the first column.
Not prevented by: no test calls nightly_dump (searched tests/ for
             "nightly_dump" and "export_rows"); the change updated no caller.
Class:       changed-default-breaks-callers
```
