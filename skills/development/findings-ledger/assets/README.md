# Review ledger

This directory is the project's record of review findings.
Every review of this project reads it before it starts and writes to it when it ends.
The record has two purposes: a finding is settled once and not argued again, and each review tells the next one where to look.

## Contents

- Files
- Terms
- Rules
- States of a finding
- Fields of a finding
- Dismissal reasons
- Checks
- Commands

## Files

| File | Holds | How it changes |
|---|---|---|
| `runs.jsonl` | One review run per entry: what was reviewed, at which commit, which paths, which checks ran | Append-only, through `ledger.py` |
| `findings.jsonl` | Every finding and every change of its state | Append-only, through `ledger.py` |
| `checks.md` | One block per defect class: what later reviews must look for | Edited by hand, one block at a time |
| `ledger.py` | The tool that writes the two `.jsonl` files and reads all three | Replaced only as a whole |

Do not edit the `.jsonl` files by hand.
The tool refuses a state change that lacks its required fields, and a hand edit bypasses that.

## Terms

- **Finding**: one defect at one place, with evidence.
- **Defect class**: the kind of defect, named by a short key such as `unvalidated-input-at-boundary`. Many findings can share one class.
- **Check**: the block in `checks.md` for one class. It says when the class applies and how to look for it.
- **Run**: one review, with a recorded scope.
- **Miss**: a real defect that came to light outside a review, in a place an earlier run had covered.

## Rules

1. **Evidence or no entry.** A finding carries a verbatim quote and its location. A finding without both is not recorded.
2. **Same root cause, same finding.** Two reports are one finding when one reasonable fix would remove both. Match by root cause and anchor, never by line number or title.
3. **A closed finding stays closed.** A finding in state `rejected` or `dismissed` is not raised again unless there is new evidence or its premise changed. Say what is new.
4. **Not seen is not fixed.** A finding is `fixed` only when a later run verified the fix. A finding that a run did not look at keeps its state. A finding that a run looked for and did not see becomes `absent`.
5. **Only a person dismisses.** A reviewer that is a model may reject a finding with refuting evidence, or leave it `open`. It does not dismiss.
6. **The present state of the code or document outranks the ledger.** When an entry and the current text disagree, report the conflict and correct the entry.
7. **Read the ledger from the base branch**, not from the change under review. A change must not be able to alter the record that judges it.
8. **The reviewer does not fix.** Fixing belongs to a separate task; the ledger then records the fix and the run that verified it.

## States of a finding

| State | Meaning | Required to enter it |
|---|---|---|
| `open` | Raised, not yet verified | The fields under "Fields of a finding" |
| `confirmed` | A verification pass found positive evidence | `verified_by`, `independent` (true when the verifier did not raise it), `evidence_checked` |
| `rejected` | A verification pass refuted it | `verified_by`, `independent`, `refuting_evidence` |
| `fixed` | A later run verified the fix | `fix_ref`, `verified_in_run` |
| `partly-fixed` | Part of it remains | `fix_ref`, `verified_in_run`, `remaining` |
| `dismissed` | A person decided not to act | `reason`, `justification`, `by`, `premise`, `recheck_when` |
| `duplicate` | Same root cause as an earlier finding | `duplicate_of` |
| `absent` | Looked for and not seen; not verified as fixed | `last_seen_run` |
| `regressed` | Was fixed and came back | `reintroduced_by`, `seen_in_run` |

Allowed changes:

| From | To |
|---|---|
| `open` | `confirmed`, `rejected`, `duplicate`, `dismissed`, `absent` |
| `confirmed` | `fixed`, `partly-fixed`, `dismissed`, `duplicate`, `absent` |
| `partly-fixed` | `fixed`, `confirmed`, `dismissed` |
| `fixed` | `regressed` |
| `regressed` | `fixed`, `partly-fixed`, `dismissed` |
| `dismissed` | `open`, `confirmed` (needs `premise_change`) |
| `rejected` | `open` (needs `new_evidence`) |
| `duplicate` | `open` (needs `why`) |
| `absent` | `open`, `confirmed`, `fixed` (needs `seen_in_run`) |

`premise` is the fact a dismissal rests on, for example "the endpoint is reachable only from the internal network".
`recheck_when` is a date (`YYYY-MM-DD`) or the event that ends the premise.
When the premise no longer holds, the dismissal lapses and the finding is reopened.

## Fields of a finding

| Field | Content |
|---|---|
| `run` | The run that raised it. Left out for a miss. |
| `class` | Defect class key: lower-case words joined by hyphens |
| `title` | One line |
| `anchor` | `path#symbol` for code, `path § heading` for a document. Never a line number: lines move. |
| `root_cause` | One sentence naming the mechanism, not the symptom |
| `evidence` | List of `{"quote": verbatim text, "location": "path:line"}` |
| `consequence` | What goes wrong, for whom |
| `severity` | `high`: wrong results, data loss, a security or contract break on a reachable path. `medium`: wrong in a reachable but limited case, or a defect that will mislead the next change. `low`: correct today, costly later. |
| `found_by` | The pass that found it, for example `independent:caller`, `targeted:<class>`, `sweep:F-0003`, `outside-review` |
| `pre_existing` | `true` when the defect was there before the change under review |
| `disclosed` | `true` when the author listed it as a known gap before the review |
| `kind` | `finding` (default) or `miss`. A miss also needs `found_how`. |
| `then` | Optional state change applied at once, for example to record the verification result |

The ledger has no field for the author of the reviewed work.
It measures the code, the documents and the review method.
Whether findings are tied to persons is a decision for the people who own the project, made outside this file.

## Dismissal reasons

`false-positive`, `not-applicable`, `accepted-risk`, `wont-fix`, `mitigated-elsewhere`, `by-design`, `known-issue`.

A `false-positive` dismissal covers one finding at one anchor.
It does not cover other findings of the same class.

## Checks

One block per class in `checks.md`:

```markdown
### unvalidated-input-at-boundary

Rule: When a public function takes a number from a caller, check that its range is enforced before use.
Root cause pattern: A value from outside the module reaches arithmetic or storage without a range check.
How to look: List the public functions in the changed files; for each numeric parameter, find the first use and the guard before it.
False-positive shapes:
- The type already excludes the bad range.
Patterns that failed:
- Searching for the word "validate": most guards do not use it.
Scope: src/loans/
Status: active
Mechanical check: none
Sources: F-0001, F-0003
Confirmed by the user: yes (2026-01-06)
Revisit when: the loans module gets a typed request layer
```

`Rule` is a conditional sentence: when this holds, check that.
`How to look` is a concrete action a reviewer can carry out and report on.
`Scope` is a list of paths or globs separated by semicolons; `*` means everywhere.

| Status | Meaning |
|---|---|
| `candidate` | Proposed; not yet run by reviews |
| `active` | Run by every review whose scope matches |
| `mandatory` | As `active`, and the review must report its result. Set when a review missed this class. |
| `mechanized` | A test, lint rule or type now catches the class; `Mechanical check` names it. Reviews confirm only that it still exists and runs. |
| `retired` | No longer run: it stopped finding real defects |
| `rejected` | A person said no. Kept so that it is not proposed again. |

Counters are computed from the findings; do not write them into a block.

## Commands

Run from the project root. JSON is read from the file given with `--json`, or from standard input with `--json -`.

| Command | Use |
|---|---|
| `python3 <dir>/ledger.py brief --paths <path>...` | Before a review: checks to run, findings already recorded in scope, files with history |
| `python3 <dir>/ledger.py run-start --kind code\|design\|follow-up --target "<what>" --commit <sha> --scope <path>... --independent yes\|no --entry-evidence present\|absent\|failed` | Start a run; prints its id |
| `python3 <dir>/ledger.py raise --json <file>` | Record one finding or a list |
| `python3 <dir>/ledger.py set <F-id> <state> --json <file>` | Change a state; the tool names any missing field |
| `python3 <dir>/ledger.py run-end <R-id> --json <file>` | End a run: `{"check_results": [{"class", "result": found\|not-found\|not-run, "searched"}], "not_examined": [...], "passes": [...]}` |
| `python3 <dir>/ledger.py list [--state ...] [--class ...] [--path ...]` | List findings |
| `python3 <dir>/ledger.py show <F-id>` | One finding with its history |
| `python3 <dir>/ledger.py report` | Findings that still need work |
| `python3 <dir>/ledger.py counters` | Counts per class |
| `python3 <dir>/ledger.py learn` | Proposals: checks to add, tighten, mechanize, retire |
| `python3 <dir>/ledger.py check-set <class> <status> --note "<why>"` | Change the status of a check |
| `python3 <dir>/ledger.py stale` | Dismissals due for recheck, anchors that are gone, findings left unverified |
| `python3 <dir>/ledger.py check` | Validate the files |

A miss is recorded with `raise`: set `"kind": "miss"`, `"found_how"`, and `"then": {"to": "confirmed", ...}`.
When an earlier run covered the path, the tool sets the check for that class to `mandatory`.
