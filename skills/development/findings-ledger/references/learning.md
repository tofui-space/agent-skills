# Learning from the ledger

How outcomes recorded in the ledger become checks that later reviews run, and how to keep that from going wrong.

## Contents

- When to run this
- Reading the counters
- The proposals
- Choosing the form: strongest first
- Writing a check
- Finding what the reviews do not look for
- Carrying a class to other projects
- What goes wrong when a ledger grows

## When to run this

- After a miss is recorded.
- When the ledger holds three or more ended runs since the last time. `ledger.py learn` records each time it runs and prints how many runs ended since; `--dry-run` prints without recording.
- When the user asks what the reviews keep finding, or how to stop a kind of defect.

Do not run it after every review.
One run rarely adds an outcome, and a learning step without new outcomes only rewords what is there.

## Reading the counters

`ledger.py counters` prints one row per class:

| Column | Meaning |
|---|---|
| raised | Findings of this class, in any state |
| confirmed | Findings that reached `confirmed` at any time, misses included |
| rejected | Findings refuted in verification |
| false positive | Findings a person dismissed as `false-positive` or `not-applicable` |
| raised again | Times a review raised a closed finding of this class again, with no new evidence |
| missed | Misses in a place an earlier run had in scope |
| outside scope | Misses in a place no run had in scope: real defects that no review missed |
| regressed | Times a fixed finding of this class came back |
| clean runs since | Runs that ran the check and found nothing, after the last confirmed finding, miss or regression |

A class with no findings yet appears when it has a block in `checks.md`, so the table also lists every class key in use.

Confirmed, missed and regressed make the ledger stricter.
Rejected, false positive and raised again make it looser.
`raised` alone says nothing; a class raised ten times and confirmed never is noise.

An occurrence is one separate time the class showed up: each run with a confirmed finding of the class counts once, and each miss and each regression counts once.

## The proposals

`ledger.py learn` prints proposals from these rules.
The numbers are this skill's defaults; the user can change them with `--mechanize-after`, `--narrow-after`, `--retire-after` and `--relax-after`.
They are small counts on purpose: one project's ledger never holds enough entries for a rate to mean anything.

| Condition | Proposal | Who decides |
|---|---|---|
| A miss in a covered place | Status `mandatory` | Automatic: the tool sets it when the miss is recorded; `learn` repeats it only for a miss no `Status note` names, so a status the user set after the miss stays |
| A miss in no scope of a run that looked for new defects | Ask why that place was not reviewed | The user |
| Confirmed at least once and no check exists | **Add**: write a `candidate` check, scoped to where the findings are | May be written without asking; it becomes `active` when the user confirms it |
| A `candidate` check and two occurrences | **Promote** it to `active` | The user |
| A confirmed finding of the class outside the check's `Scope` | **Widen** the scope to include that place | The user |
| Two occurrences | **Mechanize**: replace the review check with a test, a lint rule or a type | The user |
| At least one confirmed, and two rejected, false-positive or raised-again findings | **Narrow**: add a false-positive shape taken from the refuting evidence | The user |
| Three rejected, false-positive or raised-again findings and none confirmed or missed | **Retire** the check | The user |
| `mandatory`, and five runs in scope found nothing since the last hit | Return to `active` | The user |

Add, promote and widen make the reviews look at more; narrow and retire make them raise less that turns out wrong.

Present each proposal as one concrete change, in one or two lines: the class, the change, and the findings it rests on.
Write a `candidate` block when the add proposal is clear and say that it was written; apply every other proposal only when the user confirms it.

When a class came back (a miss or a regression) while its check was already `active` or `mandatory`, the check failed.
Do not reword it and try again: a second wording of the same instruction fails the same way.
Go to the next section.

Two changes to such a check are not a rewording, and may be proposed:

- When a false-positive shape in the block describes the code where the class came back, that shape let it through. Propose removing or narrowing it, with the finding as evidence.
- When a phrase in "How to look" cannot apply to a kind of run the project has (for example "the changed files" in a review of a module with no change), propose a wording that applies to every kind. This corrects where the check applies, not how hard it looks.

## Choosing the form: strongest first

A check in `checks.md` is the weakest way to keep a defect class from returning, because it depends on a reviewer running it well every time.
For each class that has an outcome, try these forms in order and stop at the first one that is feasible: one change the project can make with the tools it already has.
When a form needs something the project does not have yet, such as a continuous integration gate, name that as the larger decision it is, and also propose the next form down.

1. **Make it impossible.** A type, a constructor or an interface that cannot express the wrong state. Example: a `NonEmptyList` type for a value that must hold at least one item.
2. **Make a machine catch it.** A test or a lint rule that fails when the class is present. Before relying on it, show that it fails on the original defect: a test that passes on the broken code checks nothing.
3. **Tell the author before the review.** One conditional line in the project's coding standard or contribution checklist, where the author reads it while writing.
4. **Tell the reviewer.** A check in `checks.md`.

Before proposing a test or a rule, search the project for one that exists.
A test that exists but does not run as a gate (in continuous integration, or before a merge) has not removed the class: the code that brought the class back passed by it.
Propose making it a gate, and do not set `mechanized` until it is one.

For forms 1 and 2, propose the change; do not make it as part of this task.
When it exists and gates, set the check to `mechanized` and name the test or rule in `Mechanical check`.
Reviews then confirm only that it still exists and still runs.

## Writing a check

- **Rule**: one conditional sentence: "When <condition>, check <what>." A sentence without a condition applies everywhere and is skipped everywhere.
- **Root cause pattern**: the mechanism in one sentence, in terms that fit code the pattern has not been seen in yet. "A value from outside the module reaches arithmetic without a range check", not "resize_image accepts a width of zero".
- **How to look**: an action with a reportable result. Derive it from what would have found the recorded finding: which files to list, what to search for, which question to answer for each hit. "Be careful with input validation" is not an action.
- **False-positive shapes**: take them from the `rejected` findings of the class and their refuting evidence, and from the closed findings that reviews raised again (`ledger.py show <F-id>` lists the notes). Each shape tells a later reviewer when not to raise it. A shape describes code that is correct; a shape that says "this is not a false positive" belongs in the rule instead.
- **Patterns that failed**: searches that were tried and returned mostly noise. The `searches` field of the class's findings holds the searches reviews tried. Recording them saves the next reviewer the same dead end.
- **Scope**: as narrow as the evidence. One finding in one module scopes the check to that module. Widen it only after a second, separate occurrence elsewhere.
- **Sources**: the finding identifiers the check rests on. A check without sources cannot be re-examined when it is doubted.
- **Revisit when**: the change that would make the check unnecessary or wrong.

Write the block by editing only that block.
Run `ledger.py check` afterwards.

## Finding what the reviews do not look for

Counters per class show what the reviews find.
They do not show what the reviews never look for.
Two readings of the ledger help:

- **`found_by` across confirmed findings.** When every confirmed finding came from the same pass, the other passes either cover ground with no defects or are not done properly. When findings come only from the targeted pass, the reviews find only what they already expect.
- **Misses by class and by place.** A miss in a class that has no check means no pass looks for that class. A miss in a place that had runs but no findings means the place was in scope on paper only; look at what the run recorded as not examined.

Report what these readings show.
A new pass or perspective for the review method is the user's decision.

## Carrying a class to other projects

Finding instances stay in their project.
A class can travel.

- **Where**: a checks file outside any project, at a path the user names. It uses the same block format. Write `Store: <path>` above the first block of each project's `checks.md` that should use it; `ledger.py brief` then reads it.
- **What may enter**: a class with an outcome in this project (a verified fix, or a miss), or one the user asks to carry over. A candidate check that no outcome supports stays in the project.
- **In what form**: the generic rule only. Rewrite the root cause pattern and "how to look" without the project's names, paths, products or domain terms. Set `Scope` to file globs that mean the same in any project, or to `*`.
- **With what status**: `active`, written only on the user's yes. `brief` reads only `active` and `mandatory` blocks, so a block at any other status never reaches a review. A rule seen in one project may be a habit of that project; that is why the user decides.
- **Who writes**: propose the block to the user and write it on yes. The store is the user's own file; its layout and anything else in it are theirs.

When a block in the store and the code of the current project disagree, the code decides, and the block gets a narrower condition or scope.

## What goes wrong when a ledger grows

A ledger that grows can make reviews worse.
Each risk below has one countermeasure in this skill or in the ledger's rules.

| Risk | Countermeasure |
|---|---|
| A wrong lesson is copied by every later review | Checks start as `candidate`; promotion needs an outcome or the user; every check lists its source findings |
| A rule is drawn from one chance event | One occurrence scopes a check to where it was seen; it widens only after a second |
| The list grows until reviews stop following it | The brief has a limit; retire before adding; `mechanized` removes a class from review |
| An entry outlives the code it describes | `ledger.py stale`; "Revisit when" on checks; premise and recheck on dismissals |
| A dismissed finding hides a real regression | A dismissal covers one finding at one anchor and lapses with its premise |
| The ledger narrows what a reviewer looks at | The ledger is used in a second, targeted pass. A reviewer's first passes should be made without the brief, so that they are not steered by it. |
| A summary pass erases detail | Small edits only; the event files are never compacted |
| A change edits the ledger that judges it | The ledger is read and written on the base branch, in a separate worktree |
