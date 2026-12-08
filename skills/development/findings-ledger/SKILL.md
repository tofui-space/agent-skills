---
name: findings-ledger
description: "Keep a project's review findings in a ledger that every later review reads, so that a finding is settled once and each review makes the next one stricter. Sets up the ledger in the project, records findings from any review, tracks each through fixed, dismissed, rejected or regressed, records defects that a review missed, and turns outcomes into checks that later reviews must run. Use when the user asks to record, import, track or triage review findings; asks what is still open, what was dismissed and why, or whether a finding was raised before; reports a bug that a past review should have caught; asks what the reviews keep finding or how to stop a kind of defect from coming back; or says 'findings ledger', 'review ledger', 'review retro'. Do NOT use it to carry out a review, to fix a finding, or as a general issue tracker."
---

# Findings ledger

## Contents

- What this skill does
- Precedence
- Find or set up the ledger
- Tasks
  - Record
  - Triage
  - Follow-up
  - Miss
  - Learn
  - Status and upkeep
- Rules that keep the record honest
- Reference files

## What this skill does

A review that starts from nothing repeats the same findings, argues again about the ones already dismissed, and never learns which defects it keeps missing.
This skill keeps a small record in the project that fixes all three.

The record is a directory named `review-ledger/` with three files and one tool.
Once it is installed, any reviewer can use it without this skill: the directory carries its own `README.md` and its own `ledger.py`.
This skill is needed for the setup, for the decisions a person must make, and for the learning step.

Terms used throughout:

- **Finding**: one defect at one place, with evidence.
- **Defect class**: the kind of defect, named by a short key. Only the class carries over to later reviews and to other projects.
- **Check**: the entry in `checks.md` for one class: when it applies and how to look for it.
- **Run**: one review, with a recorded scope.
- **Miss**: a real defect that came to light outside a review, in a place an earlier run had covered.

The record gets stricter in one direction only: from outcomes.
A fix that was verified, a miss, and a decision by the user are outcomes.
A reviewer's impression is not.

## Precedence

An explicit instruction from the user about where the ledger lives, which findings to record, or which thresholds to use overrides the defaults here.
The rules in the installed `README.md` hold for every writer of the ledger; this skill does not relax them.
This skill never changes product code and never stages or commits the ledger: version control of the record is the user's decision.

## Find or set up the ledger

1. Search the project for `**/review-ledger/findings.jsonl`. If it exists, read the `README.md` beside it and use the `ledger.py` beside it.
2. If it does not exist, ask once where it should live. Offer `docs/review-ledger/` as the default. Do not create it unasked.
3. On yes: create the directory, copy `scripts/ledger.py` and `assets/README.md` from this skill into it, and run `python3 <dir>/ledger.py init`.
4. Tell the user that the directory is new and not committed, and that a ledger only works when it is committed with the project, so that the next review can read it.

When the installed `ledger.py` differs from the one in this skill, say so and ask before replacing it.
The three data files are never replaced.

## Tasks

| Task | When | Result |
|---|---|---|
| Record | A review produced findings, in this conversation or in a file | Findings in the ledger, each matched against what is already there |
| Triage | The user gives verdicts on findings | State changes with the fields each state requires |
| Follow-up | A fix exists for a finding | `fixed`, `partly-fixed` or still `confirmed`, verified in a run |
| Miss | A defect came to light outside a review | A finding of kind `miss`, and a mandatory check when a run had covered the place |
| Learn | Several runs exist, a miss was recorded, or the user asks what the reviews keep finding | Proposals to add, tighten, mechanize or retire checks; the user decides each |
| Status and upkeep | The user asks what is open, or the ledger has not been checked for a while | A short report, and entries that need a second look |

### Record

Use this for findings from any source: a review in this conversation, a review report in a file, comments on a change, an audit.

1. Establish the run. If the review recorded its own run, use it. Otherwise start one with the review's real scope, commit and date. A run without a scope cannot later be told apart from a run that covered everything, so ask for the scope when it is not stated.
2. For each incoming finding, read the evidence it cites, at the commit of the run. A finding whose quote cannot be found at its location is returned to the reviewer as unsupported; it is not recorded.
3. Write its root cause in one sentence, and choose its class key. Reuse an existing key when the root cause pattern in `checks.md` fits; create a key only when no existing one does.
4. Match it against the ledger (`ledger.py list --path <anchor path>`). Apply the test: would one reasonable fix remove both? Then decide:
   - Same root cause as a finding in `open`, `confirmed`, `partly-fixed` or `regressed`: do not record a second finding. Add nothing, and say which finding it matched.
   - Same as a `fixed` finding: it came back. Set that finding to `regressed`.
   - Same as a `rejected` or `dismissed` finding: record nothing unless the incoming finding brings new evidence or the premise of the dismissal changed. Say which of the two applies, or say that it was not raised again and why.
   - Same as an `absent` finding: set it back to `open` or `confirmed`.
   - No match: `raise` it.
5. Carry over the verification the review did. A finding that a separate pass confirmed goes in with `then: confirmed`. A finding that was not verified goes in as `open`. Do not upgrade it.
6. End the run with the result of every check the review ran, and with what it did not examine.

### Triage

The user decides; this skill records.
Present the findings that need a decision, highest severity first, each with its root cause, consequence and evidence location.

- For "fix it": no state change. The finding stays `confirmed` until a run verifies the fix.
- For "not acting": record `dismissed`. Ask for whatever is missing among the reason, the justification, the premise the decision rests on, and when to recheck. A dismissal without a premise cannot lapse, so it would hide the finding forever; do not accept "no premise".
- For "that is wrong": ask what refutes it, check that evidence, and record `rejected` with it.

Never dismiss on the user's behalf, and never infer a dismissal from silence.

### Follow-up

A fix is a claim until a run verified it.

1. Start a run of kind `follow-up` whose scope is the fix.
2. For each finding the fix addresses: reproduce the original evidence on the state before the fix when that is possible, then show that it no longer holds after it. Read the fix for new defects.
3. Record `fixed`, `partly-fixed` with what remains, or leave the state and say what failed.
4. Stop and return the decision to the user when the same finding stays open after three follow-up runs, or when a follow-up raises more findings than it closes. More rounds do not converge; the design question behind it needs a decision.

### Miss

A miss is the most valuable entry in the ledger: it is the only signal that says the reviews are too weak, and not too noisy.

1. Record it with `raise`, `"kind": "miss"`, how it came to light, and the same evidence a finding needs.
2. The tool lists the earlier runs whose scope covered the place. When there is one, it sets the check for that class to `mandatory`, creating a skeleton block when no check exists.
3. Fill in the block now: the rule, the root cause pattern, and how to look. Derive "how to look" from what would have found this defect in the run that missed it. Read `references/learning.md` for the wording rules.
4. Say which pass of the earlier review should have caught it, when the run recorded its passes.
5. When no run had covered the place, say so: no review missed it, and the useful question is why the place was never in scope.

### Learn

Read `references/learning.md` before this task.
In short:

1. Run `ledger.py counters` and `ledger.py learn`.
2. Turn each proposal into one concrete change and show it to the user in one or two lines: the class, the change, the evidence.
3. Apply what the user confirms, one block of `checks.md` at a time.
4. For a class that came back, propose a test, a lint rule or a type before a reworded check. A stronger check that a machine runs removes the class from review; a reworded sentence does not.

### Status and upkeep

- `ledger.py report` for what still needs work; `ledger.py counters` for the picture per class.
- `ledger.py stale` for dismissals due for recheck, anchors whose file is gone, and findings left unverified. Each line needs a decision; do not resolve them silently.
- `ledger.py check` after any hand edit of `checks.md`.

## Rules that keep the record honest

These hold in every task.

- **Small edits only.** Change one block or append one event. Never rewrite `checks.md` as a whole, and never summarize or compact the `.jsonl` files. A rewrite in one pass loses the detail that makes an entry usable.
- **A model proposes; an outcome or the user promotes.** A check written by a model starts as `candidate`. It becomes `active` when the user confirms it. The one automatic promotion is a miss, because a miss is an outcome.
- **One occurrence is an anecdote.** Do not generalize a single finding into a rule for the whole project. Scope the check to where it was seen until a second, separate occurrence widens it.
- **Keep the rejected.** A check the user rejected stays in `checks.md` with status `rejected`, so that later sessions do not propose it again.
- **Keep it short.** A review loads only the checks whose scope matches, up to a limit (12 by default). A ledger with more active checks than reviews can run is a ledger nobody follows; retire before adding.
- **The ledger is not evidence about the code.** It says what was true at a named commit. The current code decides.

## Reference files

- `assets/README.md`: the ledger's own documentation: files, states, required fields, dismissal reasons, check format, commands. It is installed into the project. Read it before the first command in a session.
- `scripts/ledger.py`: the tool. Installed into the project; run it from there.
- `references/learning.md`: how to write a check, the order of durable forms from a test down to a check, the thresholds, carrying a class to other projects, and what goes wrong when a record grows. Read for Learn and for step 3 of Miss.
- `references/sources.md`: where each rule comes from, and which sources were read in full. Read when the user asks why a rule exists.
