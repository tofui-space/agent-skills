# Design mode: entry, passes and evidence

## Contents

- What is reviewed
- Entry conditions for a design
- Choosing the passes
- The perspectives
- Evidence a design finding needs
- End states of a design candidate
- Outputs only a design review has
- The existing system
- Sibling sweep and refutation in a design
- Example of one candidate

## What is reviewed

A design document, a spec, a decision record, an RFC, an interface or API definition, a data model, or an architecture description.
The review is about whether the design will meet its goals, not about the quality of the prose.
There is no change and no base: "pre-existing" findings and the step 1 test comparison do not apply.

## Entry conditions for a design

A design can be reviewed only against something.
At step 1, read only the header and the sections that state these, and find in the document, or ask for:

- **Goals and non-goals**: what it must achieve and what it leaves out on purpose.
- **Constraints**: what it may not change, and the limits it must stay within. A constraint stated inside a goal or a non-goal (a time limit, "the payload format does not change") counts as stated.
- **The decision asked for**: what the reader is expected to approve.
- **The main uses**: the three to five situations it has to serve.

When goals or the main uses cannot be established, stop and report "not reviewable yet", naming what is missing.
A review of a design without stated goals judges it against the reviewer's taste.
When only constraints or the decision are missing, say so in the basis and continue.

These conditions are the entry evidence of a design review.
For the record: `present` when all four are stated, `absent` when some are missing, `failed` when the review stopped as not reviewable.

Record as the reference point the document's version and date, the commit it was read at, and the commit of the existing system it is compared with.

Write the Failure pass's list now, before step 2 reads the document in full (see Failure below).

## Choosing the passes

Always run Scenario walk, Failure and Consistency.
Add the others when the design has the thing they examine: an interface for Consumer, something that is deployed or run for Operator, stored data or data from outside for Trust and data.
Run Change when a decision is expensive to reverse: it creates stored data, a public interface, or something other teams build on.
Run Alternatives when a decision is expensive to reverse, or when the document has its own section on alternatives.

**Small document.** When the document is under about five pages, run the three passes above and at most two others, even when more of the rules above apply: the two where the design is most likely to be wrong.
List the rest as not run, with the reason "small scope".

**Names for the record.** `scenario-walk`, `failure`, `consumer`, `operator`, `change`, `alternatives`, `consistency`, `trust-and-data`, then `sweep` and `refute`.

## The perspectives

### Scenario walk

Take each main use and walk it through the design step by step: which part acts, with which data, and what it hands on.
Note every step the design does not answer.
A design that reads well as a description often has no answer for the third step of its own main use.

### Failure

Assume the design was built, a year passed, and it failed.
Write the most likely reasons before reading the document in full, one list per area: load and growth of data, partial failure of a dependency, migration from what exists today, daily operation, misuse.
With separate contexts, give this pass only the title, the decision asked for, the goals and the main uses for that step. In one context, write the list right after step 1 from the same parts. The purpose statement of step 2 does not exist yet.
Then look for each reason in the document.
A reason the document does not address is a candidate.

### Consumer

Add when the design defines an interface.

Write the code or the request a consumer would write for the main uses, from the interface exactly as specified.
Note every place where the consumer must know something the interface does not state.

### Operator

Add when the design is deployed or run.

- Rollout and rollback: how is it turned on, and how is it turned off again after it has run?
- How does someone know it works, and how do they know it is broken?
- What does it depend on, and what happens when each dependency is slow or down?
- What limits it, and what happens at the limit?

### Change

Name the two or three changes most likely to be asked of this design later.
For each: what has to change, and does it break those who depend on the design?
A design where the likely change touches every part has a boundary in the wrong place.

### Alternatives

- Does the document state the alternatives that were considered, and why each was rejected? Is "leave it as it is" among them?
- What would it cost to reverse this decision after it is built?
- Does the reason given for the choice still hold if one stated assumption is wrong? A decision that flips when one assumption moves is a sensitivity point; report it even when the decision is sound. An assumption that is already false is a finding, not a sensitivity point.

### Consistency

- Does the document contradict itself between sections, or between text and diagram?
- Does it describe the existing system correctly? Open the code or documents it refers to and compare. A design built on a wrong picture of today fails at the first step.
- Does it use one term for two things, or two terms for one?

### Trust and data

Add when the design stores data or accepts it from outside.

- Where are the boundaries across which data is not trusted, and what is checked at each?
- Who may do what, and where is that decided?
- Who owns each kind of data, how long does it live, and how is it removed?

## Evidence a design finding needs

1. **Quote and location**: the verbatim passage with `path § heading`. For something missing: the sections searched and the terms searched for. That recorded search is the positive evidence that the part is missing.
2. **Condition**: the scenario or situation in which the design fails.
3. **Breaks**: the goal, requirement or constraint, quoted from the document or stated by the user, with its location.
4. **Consequence**: what happens if it is built as written.

A candidate that cannot name what it breaks is not a finding; see the end states below.

One finding is one mechanism at one anchor (`path § heading`).
The anchor is the section that states the mechanism. A section that only relies on it, or where its effect is largest, is not another anchor; list it in "Siblings searched".
A second section that states its own rule with the same fault is a second finding of the same class; two mechanisms in one section are two findings.
One mechanism that breaks two goals is one finding with two "Breaks" lines. When the two goals cannot both hold, also ask the author which governs.

## End states of a design candidate

Besides confirmed, rejected and unresolved, a design candidate can end in two more states:

| State | When | Goes to |
|---|---|---|
| Confirmed | It breaks a stated goal, requirement or constraint, with the evidence above; or it allows two readings with different results, and at least one reading breaks a stated goal or main use | Findings; for an ambiguity, "Breaks" names what that reading breaks |
| Rejected | Another section, a linked document or the existing system answers it | Raised and refuted |
| Unresolved | It turns on a fact nobody could establish here, such as how an outside system behaves | Unresolved, with what would settle it |
| Question for the author | It turns on a requirement nobody stated: the answer is a decision, not a fact | Questions for the author, with why the answer matters |
| Gap | A part the passes ask for is missing (rollback, a way to know it is broken, the "leave it as it is" alternative, how data is removed) and no stated goal requires it | Gaps, with the sections searched and what the gap leaves open |

When a candidate turns on both a missing fact and a missing decision, it is a question; name the fact in it.
When a stated goal requires part of a missing piece, that part is a finding and the rest is a gap.
Do not present a guess about an unstated requirement as a defect.

## Outputs only a design review has

Besides findings, report:

- **Questions for the author** and **Gaps**, as above.
- **Sensitivity points**: decisions that depend on one assumption, with the assumption.
- **Non-risks**: decisions a pass examined and found sound. Each needs the same kind of evidence as a finding: the decision quoted and located, and what was checked against it. List only decisions a pass actually examined; an empty list is a valid result.

## The existing system

The code or documents a design describes are read as evidence, not under review.
List them in the basis as read as evidence.

- A defect in them that the design depends on belongs in the finding about the design, usually as a wrong picture of the existing system.
- Any other defect seen in them goes under "Outside the scope", with how far it was checked: run, read, or only seen.
- They can be run in a scratch copy, under the rule in "Precedence".
- When a consequence depends on a part of the existing system that is not in the repository, take what the design states about that part as given, rate the finding on it, and open an unresolved item for whether the part really behaves so.

## Sibling sweep and refutation in a design

- **Sweep**: a gap found in one interface, flow or section is looked for in the others of the same kind. When the design has only one of that kind, say so.
- **Refute**: search the rest of the document, the documents it links, and the existing system for the answer. Many candidates are answered two sections later, or by something that already exists.

## Example of one candidate

This shows the full form, written once for a candidate that survives step 7. During a pass, a note of the quote, its location and one line is enough.

```text
Candidate from the Trust and data pass
Root cause:  Account deletion removes the user row and names no step for the
             other stores that hold the same personal data.
Quote:       "Deleting an account removes the row from the users table."
             (docs/design/accounts.md § Deletion)
Searched:    § Deletion, § Data model and § Backups, for "backup", "export",
             "analytics" and "retention"; § Data model lists the analytics
             copy and the nightly export as stores of user data, and no
             section removes data from either.
Condition:   A user deletes their account.
Breaks:      "Personal data of a deleted account is gone within 30 days."
             (docs/design/accounts.md § Goals)
Consequence: Built as written, the user's data stays in the analytics copy
             and in every export taken before the deletion, with no end date.
Class:       data-copy-not-covered
```
