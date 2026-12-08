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
- What goes wrong when a record grows

## When to run this

- After a miss is recorded.
- When the ledger holds three or more ended runs since the last time.
- When the user asks what the reviews keep finding, or how to stop a kind of defect.

Do not run it after every review.
One run rarely adds an outcome, and a learning step without new outcomes only rewords what is there.

## Reading the counters

`ledger.py counters` prints one row per class:

| Column | Meaning |
|---|---|
| raised | Findings of this class, in any state |
| confirmed | Findings that reached `confirmed` at any time |
| rejected | Findings refuted in verification |
| false positive | Findings a person dismissed as `false-positive` or `not-applicable` |
| missed | Findings of kind `miss` |
| clean runs since | Runs that ran the check and found nothing, after the last confirmed finding or miss |

Two of these are outcomes that tighten: confirmed and missed.
Two are outcomes that loosen: rejected and false positive.
`raised` alone says nothing; a class raised ten times and confirmed never is noise.

## The proposals

`ledger.py learn` prints proposals from these rules.
The numbers are this skill's defaults; the user can change them with `--mechanize-after`, `--retire-after` and `--relax-after`.
They are small counts on purpose: one project's ledger never holds enough entries for a rate to mean anything.

| Condition | Proposal | Who decides |
|---|---|---|
| A miss exists for the class | Status `mandatory` | Automatic: the tool sets it when the miss is recorded |
| Confirmed at least once and no check exists | Write a `candidate` check | The user confirms before it becomes `active` |
| Two occurrences (confirmed runs plus misses) | Replace the review check with a test, a lint rule or a type | The user |
| Three rejected or false-positive findings and none confirmed or missed | Retire the check | The user |
| `mandatory`, and five runs in scope found nothing since the last hit | Return to `active` | The user |

Present each proposal as one concrete change, in one or two lines: the class, the change, and the findings it rests on.
Apply only what the user confirms.

When a class came back while its check was already `active` or `mandatory`, the check failed.
Do not reword it and try again: a second wording of the same instruction fails the same way.
Go to the next section.

## Choosing the form: strongest first

A check in `checks.md` is the weakest way to keep a defect class from returning, because it depends on a reviewer running it well every time.
For each class that has an outcome, try these forms in order and stop at the first one that is feasible:

1. **Make it impossible.** A type, a constructor or an interface that cannot express the wrong state. Example: a `DayCount` type that cannot hold a negative number.
2. **Make a machine catch it.** A test or a lint rule that fails when the class is present. Before relying on it, show that it fails on the original defect: a test that passes on the broken code checks nothing.
3. **Tell the author before the review.** One conditional line in the project's coding standard or contribution checklist, where the author reads it while writing.
4. **Tell the reviewer.** A check in `checks.md`.

For forms 1 and 2, propose the change; do not make it as part of this task.
When it exists, set the check to `mechanized` and name the test or rule in `Mechanical check`.
Reviews then confirm only that it still exists and still runs.

## Writing a check

- **Rule**: one conditional sentence: "When <condition>, check <what>." A sentence without a condition applies everywhere and is skipped everywhere.
- **Root cause pattern**: the mechanism in one sentence, in terms that fit code the pattern has not been seen in yet. "A value from outside the module reaches arithmetic without a range check", not "late_fee accepts negative days".
- **How to look**: an action with a reportable result. Derive it from what would have found the recorded finding: which files to list, what to search for, which question to answer for each hit. "Be careful with input validation" is not an action.
- **False-positive shapes**: take them from the `rejected` findings of the class and their refuting evidence. Each shape tells a later reviewer when not to raise it.
- **Patterns that failed**: searches that were tried and returned mostly noise. Recording them saves the next reviewer the same dead end.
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

- **Where**: a checks file outside any project, at a path the user names. It uses the same block format, and a review reads it with `ledger.py brief --store <file>`.
- **What may enter**: a class with an outcome in this project (a verified fix, or a miss), or one the user asks to carry over. A candidate check that no outcome supports stays in the project.
- **In what form**: the generic rule only. Rewrite the root cause pattern and "how to look" without the project's names, paths, products or domain terms. Set `Scope` to file globs that mean the same in any project, or to `*`.
- **With what status**: `candidate` until the class is confirmed in a second project or the user sets it to `active`. A rule seen in one project is a habit of that project until something else shows it is general.
- **Who writes**: propose the block to the user and write it on yes. The store is the user's own file; its layout and anything else in it are theirs.

When a block in the store and the code of the current project disagree, the code decides, and the block gets a narrower condition or scope.

## What goes wrong when a record grows

A record that grows can make reviews worse.
Each risk below has one countermeasure in this skill or in the ledger's rules.

| Risk | Countermeasure |
|---|---|
| A wrong lesson is copied by every later review | Checks start as `candidate`; promotion needs an outcome or the user; every check lists its source findings |
| A rule is drawn from one chance event | One occurrence scopes a check to where it was seen; it widens only after a second |
| The list grows until reviews stop following it | The brief has a limit; retire before adding; `mechanized` removes a class from review |
| An entry outlives the code it describes | `ledger.py stale`; "Revisit when" on checks; premise and recheck on dismissals |
| A dismissed finding hides a real regression | A dismissal covers one finding at one anchor and lapses with its premise |
| The record narrows what a reviewer looks at | The record is used in a second, targeted pass. A reviewer's first passes should be made without the brief, so that they are not steered by it. |
| A summary pass erases detail | Small edits only; the event files are never compacted |
| A change edits the record that judges it | The ledger is read from the base branch |
