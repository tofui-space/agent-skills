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
- Rules that keep the ledger honest
- Reference files

## What this skill does

A review that starts from nothing repeats the same findings, argues again about the ones already dismissed, and never learns which defects it keeps missing.
This skill keeps a small record in the project that fixes all three.

The ledger is a directory named `review-ledger/` with three files and one tool.
Once it is installed, any reviewer can use it without this skill: the directory carries its own `README.md` and its own `ledger.py`.
This skill is needed for the setup, for the decisions a person must make, and for the learning step.

The README's Terms section defines finding, anchor, defect class, check, run and miss. Only the class carries over to other projects; findings stay in this one.
One more term is used here:

- **Outcome**: a fact about a finding that does not rest on a reviewer's impression: a confirmation by evidence, a refutation, a verified fix, a regression, a miss, or a decision by the user.

The ledger gets stricter in one direction only: from outcomes.
Confirmations, regressions and misses make it stricter; refutations, false-positive dismissals and closed findings raised again make it looser.
A reviewer's impression changes nothing.

## Precedence

An explicit instruction from the user about where the ledger lives, which findings to record, or which thresholds to use overrides the defaults here.
One exception: the ledger's own directory is always named `review-ledger/`, because every reader finds it by that name; the user chooses its parent directory.
Against other skills: when the user asks for a re-review, the review method's follow-up runs and records through the README. This skill's Follow-up verifies the fix of a recorded finding on its own, when the user asks only for that.
The rules in the installed `README.md` hold for every writer of the ledger; this skill does not relax them.
This skill never changes product code and never stages or commits the ledger: version control of the ledger is the user's decision.
Every reproduction (in Record, Follow-up and Miss) runs in a separate worktree (`git worktree add --detach`) or a scratch copy, and leaves the working tree as it was: no changed file, no new file such as a bytecode cache. During a reproduction, ask before anything that writes to a database, a remote service or other shared state; the worktree, the scratch copy and the ledger's own writes need no yes.

## Find or set up the ledger

1. Search the project for `**/review-ledger/findings.jsonl`. If it exists, read the `README.md` beside it and use the `ledger.py` beside it.
2. If it does not exist, ask once where it should live. Offer `docs/review-ledger/` as the default. The user may choose another parent directory; the directory itself is named `review-ledger/`. Do not create it unasked.
3. On yes: create the directory, copy `scripts/ledger.py` and `assets/README.md` from this skill into it, and run `python3 <dir>/ledger.py init`.
4. Tell the user that the directory is new and not committed, and that a ledger only works when it is committed with the project, so that the next review can read it.

Compare an installed ledger with this skill's copies: `cmp <dir>/ledger.py <skill>/scripts/ledger.py` and `cmp <dir>/README.md <skill>/assets/README.md`.
When either differs, say so and ask before replacing it.
The three data files are never replaced.

The ledger belongs to the base branch, not to a change under review; the README's section "Where the ledger is read and written" says how to write it from a branch.
After any task that wrote to the ledger, run `ledger.py stale` and report its lines, and tell the user which of the ledger's files changed and that they are not committed.

## Tasks

| Task | When | Result |
|---|---|---|
| Record | A review produced findings, in this conversation or in a file | Findings in the ledger, each matched against what is already there |
| Triage | The user gives verdicts on findings | State changes with the fields each state requires |
| Follow-up | The user asks only to verify the fix of a recorded finding, not for a re-review | `fixed`, `partly-fixed` or still `confirmed`, verified in a run |
| Miss | A defect came to light outside a review | A confirmed finding of kind `miss`, and a mandatory check when a run had covered the place |
| Learn | Several runs exist, a miss was recorded, or the user asks what the reviews keep finding | Proposals to add, promote, widen, narrow, mechanize or retire checks; the user decides each |
| Status and upkeep | The user asks what is open, what was dismissed and why, or whether a finding was raised before | A short report, and entries that need a second look |

### Record

Use this for findings from any source: a review in this conversation, a review report in a file, comments on a change, an audit.

1. **Establish the run.** If the review recorded its own run, use it. Otherwise start one with `--date` set to the review's date, and with its real scope and commit. A run without a scope cannot later be told apart from a run that covered everything, so ask for the scope when it is not stated. For `--independent`, `--contexts` and `--entry-evidence`, take what the review states and record `unknown` where it does not; the README defines each value. Do not guess them.
2. **Read the evidence** each incoming finding cites, at the commit of the run (`git show <commit>:<path>`). When that commit is not in the repository, read the current file and say so. A finding whose quote cannot be found at its location is returned to the reviewer as unsupported: it is not recorded as a finding, and step 7 lists it in the run's `not_examined`.
3. **Match it** against the ledger before choosing anything else. Run `ledger.py list --path <path>` for each path its evidence cites. Run `ledger.py counters` to see the class keys in use, then `ledger.py list --class <key>` for the one it most likely has. Two reports are the same finding when they name the same mechanism at the same anchor (README rule 2). Then:
   - Same as a finding in `open`, `confirmed`, `partly-fixed` or `regressed`: do not raise it again. Record a note on that finding with the run, and say which finding it matched. When the finding is `open` and the review verified it, also set it to `confirmed`, carrying the verification over as in step 6.
   - Same as a `fixed` finding: it came back. When the review verified it, carry that over as in step 6. Otherwise check it now, at the run's commit and with any reproduction the review gives, and record this session as the verifier with today's date. If it holds, `set` the finding to `regressed` with the evidence at the run's commit. If it cannot be checked, record a note and leave it `fixed`.
   - Same as a `rejected`, `dismissed` or `duplicate` finding: when the incoming finding brings new evidence or the premise of the decision changed, reopen it with `set <F-id> open` and the field the README's table of allowed changes names for leaving that state (`new_evidence`, `premise_change` or `why`), and say what is new. When the review verified it, then confirm it as in step 6. Otherwise record a note with `"raised_again": true`, the run and a short text, and change no state.
   - Same as an `absent` finding: set it back to `open` or `confirmed`.
   - No match, including the same mechanism at another anchor: go on to step 4.

   Then take the earlier findings the review says it looked for and did not see: set each to `absent`, with `last_seen_run` the run in which it was last seen. A finding the review did not look at keeps its state (README rule 5).
4. **Choose the class.** `ledger.py counters` lists every class key in use, with or without a check; `checks.md` holds the root cause pattern of those that have one. Reuse a key whose pattern fits. Create a key only when none does.
5. **Fill the fields the review did not state.** Assign `severity` from the consequence and the README's definitions, and tell the user it was assigned here. Set `found_by` to the pass the review names, or to `review`. Set `pre_existing` only when the review was of a change. Never write evidence or a consequence the review does not support.
6. **Carry over the verification the review did.** Do not upgrade it.
   - Verified by a separate pass or person: `"then": {"to": "confirmed", ...}` with `independent: true`.
   - Verified by the reviewer who raised it (it ran the code, reproduced the failure): the same, with `independent: false`.
   - Not verified: leave it `open`, with `settle_by` when the review says what would settle it.
7. **End the run** with the result of every check the review reports, and of every `mandatory` check in scope as the README's "Fields of a run" says for a review that does not mention it; the tool will not end the run without one. Record `not_examined` as the review states it, or the single item "not stated by the review". Record `passes` as the review names them, or none.
8. **Tell the user** the run, what became of each incoming finding, which findings need a decision (offer Triage), and that the ledger files changed and are not committed.

### Triage

The user decides; this skill records.
Present the findings that need a decision, highest severity first, each with its root cause, consequence and evidence location.

- For "fix it": no state change. The finding stays `confirmed` until a run verifies the fix.
- For "not acting": record `dismissed`. Ask for whatever is missing among the reason, the justification, who decided (`by`), the premise the decision rests on, and when to recheck. A dismissal without a premise cannot lapse, so it would hide the finding forever; do not accept "no premise".
- For "that is wrong": ask what refutes it, check that evidence, and record `rejected` with it.

Never dismiss on the user's behalf, and never infer a dismissal from silence.

### Follow-up

A fix is a claim until a run verified it.
When the user asks for a re-review, the review method does the follow-up itself; record its results with Record.

1. Start a run of kind `follow-up` whose scope is the fix.
2. For each finding the fix addresses: reproduce the original evidence on the state before the fix when that is possible, as Precedence says, then show that it no longer holds after it. A finding still `open` first goes to `confirmed` when the reproduction shows the defect on the state before the fix, or to `absent` when the reproduction ran there and the defect did not appear. When no reproduction can run, leave it `open` with `settle_by`, and do not record a fix for it.
3. Record `fixed`, `partly-fixed` with what remains, or leave the state and say what failed.
4. Reading the fix for new defects is a review: offer one instead of doing it here.

### Miss

A miss is the most valuable entry in the ledger: it is the only signal that says the reviews are too weak, and not too noisy.

1. **Verify it.** A miss is recorded as `confirmed`, so this task verifies it before recording, and is the verifier. Set `independent` as the README defines it: `true` when someone else reported the defect and this session checked the evidence itself, `false` when this session found it. Read the evidence at the commit where the defect was seen; when only the date is known, use the last commit before it (`git rev-list -1 --before=<date> HEAD`). Record that commit in `commit`. Reproduce the failure when a call or a test can show it without changing the working tree; when no caller in the repository links the reproduced code to the reported symptom, say so in `evidence_checked`. When it cannot be verified, record nothing and tell the user what would verify it.
2. **Match it** as in Record step 3. A miss that is an existing finding is not a new one: a `fixed` finding becomes `regressed`, a closed finding is reopened with the miss as its new evidence, and an open one gets a note.
3. **Raise it** with `"kind": "miss"`, `found_how`, `found_on`, and `introduced_by` when the commit that introduced it can be found (`git log -S '<quote>' -- <path>`). The tool prints the earlier runs that could have seen it and what it did to the class's check, as the README's Commands section describes. Note the status it says the check had before.
4. **The check block.** What to write depends on what the tool found:
   - A block it copied from the store (the tool says "copied from the store"): add the miss to `Sources`; its wording failed once, so do not reword it, propose a stronger form under Learn.
   - A skeleton it just created: fill in the rule, the root cause pattern, how to look, a scope as narrow as the evidence, and the sources. Derive "how to look" from what would have found this defect in the run that missed it. Read `references/learning.md` for the wording rules. Write it without asking: an outcome set its status. Leave "Confirmed by the user: no".
   - A block that was `candidate` or `active` before the miss: add the miss to `Sources`. Its wording failed once; do not reword it, propose a stronger form under Learn.
   - A block that was already `mandatory`: add the miss to `Sources` and nothing else. The check failed while it was required, so the next step is a type, a test or a lint rule, proposed under Learn.
   - A block that was `rejected`, `retired` or `mechanized` (the tool says "was rejected", "was retired" or "was mechanized"): add the miss to `Sources` and tell the user. For `rejected` or `retired`, an outcome has overridden their earlier decision; for `mechanized`, the mechanical gate let the class through. Ask whether the check stays `mandatory`, and change the status only on their answer.
   - When the miss lies outside the block's `Scope`, the check was not wrong, its scope was too narrow: add the miss to `Sources` and propose widening the scope under Learn. The runs the tool lists had the place in their scope; that is not the same as the check's scope.
   - Change nothing else in a block the user confirmed without asking.
5. **Name the pass that should have caught it.** For each run the tool listed, name the pass among its recorded passes whose question covers this defect. When a run recorded no passes, say so; do not guess one.
6. **When no run had covered the place,** say so: no review missed it, and the useful question is why the place was never in scope.
7. **Tell the user** the finding, the runs that covered it, the change to the check, and that the ledger files changed and are not committed. Offer Learn: a recorded miss is one of its triggers.

### Learn

Read `references/learning.md` before this task.
In short:

1. Run `ledger.py counters`, then `ledger.py learn`. `learn` records that it ran, which is what "since the last time" in `learning.md` counts from.
2. Turn each proposal into one concrete change and show it to the user in one or two lines: the class, the change, the findings it rests on.
3. A `candidate` block may be written without asking, because reviews do not run candidates; say that it was written. When the store named in `checks.md` holds the class, copy the store's block instead of writing a new one, and change it there. Every other change waits for the user's yes, and is applied one block of `checks.md` at a time.
4. For a class that came back, propose a type, a test or a lint rule before a reworded check, in the order `learning.md` gives. A check that a machine runs removes the class from review; a reworded sentence does not.

### Status and upkeep

- `ledger.py report` for what still needs work; `ledger.py counters` for the picture per class; `ledger.py block <F-id>` to print a finding in a review report's form.
- `ledger.py list --state dismissed` and `ledger.py show <F-id>` for what was dismissed and why; `ledger.py list --path <path>` or `--class <key>` for whether a finding was raised before.
- `ledger.py stale` for dismissals due for recheck, anchors whose file is gone, and findings still open after two later runs. Each line needs a decision; do not resolve them silently. A dismissal whose recheck is an event is listed every time; it needs a decision only once that event has happened.
- `ledger.py check` after any hand edit of `checks.md`.

## Rules that keep the ledger honest

These hold in every task, beside the README's own rules.

- **Small edits only.** Change one block or append one event. Never rewrite `checks.md` as a whole, and never summarize or compact the `.jsonl` files. A rewrite in one pass loses the detail that makes an entry usable.
- **A model proposes; an outcome or the user promotes.** A check written by a model starts as `candidate`, and becomes `active` when the user confirms it. The one automatic promotion is a miss in a covered place, because a miss is an outcome.
- **One occurrence is an anecdote.** Do not generalize a single finding into a rule for the whole project. Scope the check to where it was seen until a second, separate occurrence widens it.
- **Keep the rejected.** A check the user rejected stays in `checks.md` with status `rejected`, so that later sessions do not propose it again. The one exception is a miss in a covered place (Miss step 4); the user then decides whether it stays `mandatory`.
- **Keep it short.** A review loads only the checks whose scope matches: every `mandatory` one, and `active` ones until the total reaches a limit (12 by default). A ledger with more active checks than reviews can run is a ledger nobody follows; retire before adding.

## Reference files

- `assets/README.md`: the ledger's own documentation: files, where it is read and written, states, required and optional fields, run values, dates, dismissal reasons, check format, commands. It is installed into the project. Read it before the first command in a session.
- `scripts/ledger.py`: the tool. Installed into the project; run it from there.
- `references/learning.md`: the proposals and their thresholds, how to write a check, the order of durable forms from a type down to a check, carrying a class to other projects, and what goes wrong when a ledger grows. Read for Learn and for step 4 of Miss.
- `references/sources.md`: where each rule comes from, and which sources were read in full. Read when the user asks why a rule exists.
