# Review ledger

This directory is the project's ledger of review findings.
Every review of this project runs its brief before it starts, opens the brief only after its own passes, and writes to the ledger when it ends.
The ledger has two purposes: a finding is settled once and not argued again, and each review tells the next one where to look.

## Contents

- Files
- Terms
- Rules
- Where the ledger is read and written
- States of a finding
- Fields of a finding
- Fields of a run
- Dates
- Dismissal reasons
- Checks
- Commands

## Files

| File | Holds | How it changes |
|---|---|---|
| `runs.jsonl` | One entry when a review run starts and one when it ends; one entry each time `learn` runs | Append-only, through `ledger.py` |
| `findings.jsonl` | Every finding, every change of its state, every note on it | Append-only, through `ledger.py` |
| `checks.md` | One block per defect class: what later reviews must look for | Edited by hand, one block at a time |
| `ledger.py` | The tool that writes the two `.jsonl` files and reads all three | Replaced only as a whole |

Do not edit the `.jsonl` files by hand.
The tool refuses a state change that lacks its required fields, and a field it does not know; a hand edit bypasses both.

## Terms

- **Finding**: one defect, with one root cause, at one anchor, with evidence.
- **Anchor**: where the finding lives: `path#symbol` for code, `path § heading` for a document.
- **Defect class**: the kind of defect, named by a short key such as `query-built-from-string`. Many findings can share one class.
- **Check**: the block in `checks.md` for one class. It says when the class applies and how to look for it.
- **Run**: one review, with a recorded scope.
- **Miss**: a real defect that came to light outside a review. It counts as missed when an earlier run had its place in scope; otherwise it lay outside every review's scope, and no review missed it.

## Rules

1. **Evidence or no entry.** A finding carries a verbatim quote and its location. A finding without both is not recorded.
2. **One root cause at one anchor is one finding.** Two reports are the same finding when they name the same mechanism (the same missing or wrong step, on the same data) at the same anchor. The same mechanism at another anchor is a separate finding of the same class. The anchor is where the mechanism is stated (the code that does it, the section that decides it); a place that only relies on it is not another anchor and goes in `searches`. Several places inside one anchor are one finding with several evidence items. Never match by line number or title.
3. **A closed finding stays closed.** A finding in state `rejected`, `dismissed` or `duplicate` is not raised again unless there is new evidence or its premise changed. When a review raises it again without either, record a note with `"raised_again": true` and change no state; the count shows the next learning step which settled points reviews keep raising.
4. **A verification moves the state.** When a review verifies a finding that is `open` in the ledger, it moves it to `confirmed` or `rejected` with that verification; it does not raise it again.
5. **Not seen is not fixed.** A finding is `fixed` only when a later run verified the fix. A finding that a run did not look at keeps its state. A finding that a run looked for and did not see becomes `absent`.
6. **Only a person dismisses.** A reviewer that is a model may reject a finding with refuting evidence, or leave it `open`. It does not dismiss.
7. **The present state of the code or document outranks the ledger.** When an entry and the current text disagree, report the conflict and record a note on the finding with the current evidence. Do not change its state for that alone.
8. **The ledger belongs to the base branch**, not to the change under review. See the next section.
9. **The reviewer does not fix.** Fixing belongs to a separate task; the ledger then records the fix and the run that verified it.

## Where the ledger is read and written

A change must not be able to alter the ledger that judges it.
So when the work under review is a branch or uncommitted changes, both reading and writing happen in a separate worktree of the base branch:

```sh
git worktree add --detach <scratch-dir>/ledger-base <base-branch>
python3 <scratch-dir>/ledger-base/<ledger-dir>/ledger.py brief --paths <path>... > <scratch-dir>/brief.md
```

Run every later command of that review with the `ledger.py` in that worktree.
Leave the changes there uncommitted, and tell the user the path: committing them to the base branch is the user's decision.
Identifiers are counted from the ledger in that worktree. Until one review's entries are committed to the base branch, a second review's worktree neither sees them nor gets distinct identifiers. When both are committed, every command except `init` and `check` stops on an identifier used twice, and `ledger.py check` lists them. With the user's yes, renumber the later review by hand, the one hand edit of these files: after a merge, each review's lines stay together in each file, and the later review's lines are those after the earlier review's. Give its run and each of its findings the next free identifier, change the events below those lines that name them, and add back an `end` line for its run when the merge kept only one of two identical ones.
When the change under review itself edits the ledger directory, say so in the review.

When the work under review is already on the base branch (a module at a commit, a design document), read and write the ledger in place.

Save the brief to a file without reading it, and open it only after your own passes over the work: a reviewer that reads the expected findings first tends to find those and stop.
Until then, leave the ledger directory out of every search of the repository: its files hold the earlier findings verbatim.

A run that is recorded at the end of a review gives `run-start` the date the review began (`--date`).

A finding raised in the review of a change exists only in that change until it merges; the run's commit says where it was seen.
When the change is abandoned, set each of its findings that is still open or confirmed to `absent`, with `last_seen_run` the review's run and the note "change abandoned". A finding it moved to `regressed` goes back to `fixed`, with its earlier `fix_ref` and `verified_in_run` and the same note: the base branch still has the fix.

## States of a finding

| State | Meaning | Required to enter it |
|---|---|---|
| `open` | Raised, not yet verified | The fields under "Fields of a finding" |
| `confirmed` | A verification found positive evidence | `verified_by`, `independent`, `evidence_checked` |
| `rejected` | A verification refuted it | `verified_by`, `independent`, `refuting_evidence` |
| `fixed` | A later run verified the fix | `fix_ref`, `verified_in_run` |
| `partly-fixed` | Part of it remains | `fix_ref`, `verified_in_run`, `remaining` |
| `dismissed` | A person decided not to act | `reason`, `justification`, `by`, `premise`, `recheck_when` |
| `duplicate` | Same root cause and anchor as an earlier finding | `duplicate_of` |
| `absent` | Looked for and not seen; not verified as fixed | `last_seen_run` |
| `regressed` | Was fixed and came back | `reintroduced_by`, `seen_in_run`, `evidence`, `verified_by`, `independent`, `evidence_checked` |

- `verified_by`: who verified it, in a few words, for example "refutation pass, separate context" or "the reviewer who raised it".
- `independent`: `true` when the verifier is not the pass or person that raised the finding, and checked the evidence itself instead of relying on the raiser's reasoning. A refutation run in the same context as the passes is `false`, and so is a miss this session found itself.
- `evidence_checked`: what was opened, run or searched, and what it showed.
- `refuting_evidence`: the quote and location that refute it. For a finding that depends on something existing (a caller, a thread, a requirement), a search that could have found it and did not, with what was searched.
- `reintroduced_by`: the commit that brought it back, as `<sha> <subject>`, or `unknown`.
- `evidence` on `regressed`: the quotes and locations at the commit of the run that saw it come back; the old ones may no longer exist. A regression may also carry `severity`, `trigger`, `not_prevented_by`, `searches` and `fix_must` as they are now; they replace the earlier values when the finding is read or printed.

A report that a fixed finding came back, which nobody verified, does not move it to `regressed`. Record a note on it, and leave it `fixed` until a run verifies the report.

Any state change may also carry `note` and `run` (the run in which the change was made).

Allowed changes:

| From | To |
|---|---|
| `open` | `confirmed`, `rejected`, `duplicate`, `dismissed`, `absent` |
| `confirmed` | `fixed`, `partly-fixed`, `dismissed`, `duplicate`, `absent` |
| `partly-fixed` | `fixed`, `confirmed`, `dismissed` |
| `fixed` | `regressed` |
| `regressed` | `fixed`, `partly-fixed`, `dismissed`, `absent` |
| `dismissed` | `open`, `confirmed` (needs `premise_change`) |
| `rejected` | `open` (needs `new_evidence`) |
| `duplicate` | `open` (needs `why`) |
| `absent` | `open`, `confirmed`, `fixed` (needs `seen_in_run`) |

`premise` is the fact a dismissal rests on, for example "the endpoint is reachable only from the internal network".
`recheck_when` is a date (`YYYY-MM-DD`) or the event that ends the premise.
When the premise no longer holds, the dismissal lapses and the finding is reopened.

## Fields of a finding

Required:

| Field | Content |
|---|---|
| `run` | The run that raised it. Left out for a miss. |
| `class` | Defect class key: lower-case words joined by hyphens. Before creating one, list the keys in use with `ledger.py counters` and reuse one whose root cause pattern fits. |
| `title` | One line |
| `anchor` | `path#symbol` for code, `path § heading` for a document. Never a line number: lines move. |
| `root_cause` | One sentence naming the mechanism, not the symptom |
| `evidence` | List of `{"quote": verbatim text, "location": "path:line"}`. A quote over several lines takes `path:first-last`; a document takes `path § heading`. For something missing, quote the code or text that should have had it. |
| `consequence` | What goes wrong, for whom |
| `severity` | `high`: wrong results, data loss, a security or contract break on a reachable path. `medium`: wrong in a reachable but limited case, or a defect that will mislead the next change. `low`: correct today, costly later. |
| `found_by` | The pass that found it, or a list when several did. Forms: `independent:<pass>` with the pass name the review method uses, `targeted:<class>`, `sweep:<F-id>`, `review` when a review did not record its pass, `outside-review` for a miss. |

Optional:

| Field | Content |
|---|---|
| `kind` | `finding` (default) or `miss`. A miss also needs `found_how`. |
| `found_how` | For a miss: how the defect came to light (a test, an incident, a user report) |
| `found_on` | For a miss: the date it came to light, when that is not the day it is recorded |
| `introduced_by` | For a miss: the commit that introduced the defect, when known, as `<sha>` or `<sha> <subject>`. Lets the tool tell which earlier runs could have seen it; the tool says when it cannot find the commit. |
| `commit` | For a miss: the commit at which its evidence was read |
| `pre_existing` | `true` when the defect was present at the base of the change under review. Leave it out for a review that has no change, such as a module at one commit or a design document. |
| `disclosed` | `true` when the author listed it as a known gap before the review |
| `trigger` | The input, state, sequence or scenario that reaches it |
| `breaks` | For a design: the goal, requirement or constraint it breaks, quoted with its location |
| `not_prevented_by` | The guard, type or test that was looked for and is absent or insufficient |
| `fix_must` | The condition that has to hold after a fix, in one line |
| `searches` | List of searches tried for siblings or for something missing, each with what it found |
| `settle_by` | For a finding left `open` because it could not be settled: what would settle it |
| `then` | A state change applied at once, for example to record the verification result |

The optional fields let `ledger.py block` print a finding in a review report's form, so the content is written once.

The ledger has no field for the author of the reviewed work.
It measures the code, the documents and the review method.
Whether findings are tied to persons is a decision for the people who own the project, made outside this file.

## Fields of a run

| Field | Values |
|---|---|
| `--kind` | `code`, `design` or `follow-up` |
| `--commit` | The commit the run looked at. For a document, its commit or version. |
| `--scope` | The paths in scope. `--out-of-scope` lists paths left out on purpose. |
| `--independent` | `yes` when the reviewer wrote none of the work, `no` when it wrote some, `unknown` when an imported review does not say |
| `--contexts` | `separate` when the passes and the refutation ran in contexts that did not see each other's results, `one` when they did not, `unknown` when not stated |
| `--entry-evidence` | Code: `present` when the author supplied the output of every project command (the tests, lint and build the project names); `absent` when the author supplied none or only some (say which in the review; a statement such as "fully tested" is not output); `failed` when one of them fails, in the supplied output or when the reviewer ran it. Design: `present` when goals, constraints, the decision asked for and the main uses are stated; `absent` when some are missing; `failed` when goals or main uses are missing and the design was not reviewable. `unknown` when an imported review does not say. |

When a run ends it records:

- `check_results`: one item per check the review ran: `{"class", "result", "searched"}` with result `found` or `not-found`, or `{"class", "result": "not-run", "reason"}`. Every `mandatory` check whose scope matches the run must have one; the tool refuses to end the run otherwise. For an imported review that does not mention a mandatory check: when it reported a finding of that class inside the check's scope, record `found` with `searched` "not stated by the review"; otherwise record `not-run` with the reason "not reported by the review".
- `not_examined`: one string per path, behavior or section in scope that was not examined, with the reason. An imported finding returned as unsupported is listed here too, as "returned unsupported: <title>; quote not found at <location>", so the run keeps a trace of it.
- `passes`: the names the review method gives its passes, in the order they ran. A run that records none cannot later say which pass should have caught a miss.

## Dates

`--date YYYY-MM-DD` records a date other than today; it can stand before or after the command.
When importing an old review, give its date to the run and to every event the review itself produced: its findings, their verification by the reviewer, its check results, and the notes that record what it raised again.
Use today's date for what happens now: a verification done now, a triage decision, a miss recorded now.
A verification carried over from the review names the reviewer (`independent: false` when the reviewer raised it) and takes the review's date; one done now names this session and takes today's date.
For a miss, put the day it came to light in `found_on`.

## Dismissal reasons

`false-positive`, `not-applicable`, `accepted-risk`, `wont-fix`, `mitigated-elsewhere`, `by-design`, `known-issue`.

A `false-positive` dismissal covers one finding at one anchor.
It does not cover other findings of the same class.

## Checks

One block per class in `checks.md`.
The block below shows the format; it is not a check this project runs.

```markdown
### query-built-from-string

Rule: When code sends a database query that includes a value from a caller, check that the value is passed as a parameter.
Root cause pattern: A caller's value is joined into the text of a query instead of being bound as a parameter.
How to look: Search the changed files for query calls; for each, find whether any part of the query text is built with formatting or concatenation.
False-positive shapes:
- The joined part is a column name chosen from a fixed list in the same function.
Patterns that failed:
- Searching for "SELECT": most queries in this project are built by the query builder.
Scope: src/reports/
Status: active
Mechanical check: none
Sources: F-0007, F-0011
Confirmed by the user: yes (2026-01-06)
Revisit when: the reports module moves to the query builder
```

`Rule` is a conditional sentence: when this holds, check that.
`How to look` is a concrete action a reviewer can carry out and report on.
`Scope` is a list of paths or globs separated by semicolons; `*` means everywhere.
`Status note:` lines are added by the tool when the status changes; earlier ones are kept.
A line `Store: <path>` above the first block names a checks file kept outside the project, with classes carried from other projects; `brief` reads its `active` and `mandatory` blocks too. A project block with the same key wins unless it is a `candidate`. Before writing a project block for a class the store holds, copy the store's block and change the copy; a miss does that by itself.

| Status | Meaning |
|---|---|
| `candidate` | Proposed; not yet run by reviews |
| `active` | Run by every review whose scope matches |
| `mandatory` | As `active`, and the review must report its result. Set when a review missed this class. |
| `mechanized` | A test, lint rule or type now catches the class and runs as a gate; `Mechanical check` names it. Reviews confirm only that it still exists and runs. |
| `retired` | No longer run: it stopped finding real defects |
| `rejected` | A person said no. Kept so that it is not proposed again. |

Counters are computed from the findings; do not write them into a block.

## Commands

Run from the project root, or from the worktree described above.
JSON is read from the file given with `--json`, or from standard input with `--json -`.
`<dir>` is this directory.

Before a review: the checks to run, the findings already recorded in scope, the files with history. Save the output to a file and open it only after your own passes (see "Where the ledger is read and written").

```sh
python3 <dir>/ledger.py brief --paths <path>...
```

Start a run; it prints the run's id. Each value is explained under "Fields of a run".

```sh
python3 <dir>/ledger.py run-start --kind <kind> --target "<what>" --commit <sha> --scope <path>... --independent <yes|no|unknown> --contexts <separate|one|unknown> --entry-evidence <value>
```

Record findings and changes.

```sh
python3 <dir>/ledger.py raise --json <file>            # one finding or a list
python3 <dir>/ledger.py set <F-id> <state> --json <file>
python3 <dir>/ledger.py note <F-id> --json <file>      # {"text", "run", "raised_again", "evidence"}
python3 <dir>/ledger.py run-end <R-id> --json <file>   # {"check_results", "not_examined", "passes"}
```

Read.

```sh
python3 <dir>/ledger.py list [--state <s>...] [--class <key>] [--path <path>...]
python3 <dir>/ledger.py show <F-id>          # history and notes
python3 <dir>/ledger.py block <F-id>...      # findings in the form of a review report
python3 <dir>/ledger.py report               # findings that still need work
python3 <dir>/ledger.py counters             # counts per class, and every class key in use, a store's included
python3 <dir>/ledger.py stale                # dismissals due for recheck, anchors gone, findings still open after two later runs
python3 <dir>/ledger.py check                # validate the files
```

Learn and maintain checks.

```sh
python3 <dir>/ledger.py learn [--dry-run]    # proposals; records that learn ran unless --dry-run
python3 <dir>/ledger.py check-set <class> <status> --note "<why>"
```

A miss is recorded with `raise`: set `"kind": "miss"`, `"found_how"`, and `"then": {"to": "confirmed", ...}`.
The tool prints the earlier runs that could have seen it (a `follow-up` run that recorded no passes only verified fixes, and does not count): one of its places (the anchor, or a path its evidence cites) was in their scope and existed at their commit, before it came to light; it prints the passes each recorded.
When there is one, it sets the check for that class to `mandatory` and says what the status was before. When the project has no block for the class, or only a `candidate`, it copies the block of a store named on a `Store:` line, with `Sources` set to the miss; with no store block either, it adds a skeleton block. A check that was already `mandatory` gets only a `Status note` naming the miss.
