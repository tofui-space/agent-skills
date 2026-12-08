# Design mode: entry, passes and evidence

## Contents

- What is reviewed
- Entry conditions for a design
- Choosing the passes
- The perspectives
- Evidence a design finding needs
- Questions are not findings
- Outputs only a design review has
- Sibling sweep and refutation in a design
- Example of one candidate

## What is reviewed

A design document, a spec, a decision record, an RFC, an interface or API definition, a data model, or an architecture description.
The review is about whether the design will meet its goals, not about the quality of the prose.

## Entry conditions for a design

A design can be reviewed only against something.
Before the passes, find in the document, or ask for:

- **Goals and non-goals**: what it must achieve and what it leaves out on purpose.
- **Constraints**: what it may not change, and the limits it must stay within.
- **The decision asked for**: what the reader is expected to approve.
- **The main uses**: the three to five situations it has to serve.

When goals or the main uses cannot be established, stop and report "not reviewable yet", naming what is missing.
A review of a design without stated goals judges it against the reviewer's taste.

Record the document's version or commit and its date as the reference point.

## Choosing the passes

Always run Scenario walk, Failure, and Consistency.
Add the others when the design has the thing they examine: an interface for Consumer, something that is deployed for Operator, stored or outside data for Trust and data.
Run Change and Alternatives for any decision that is expensive to reverse.

## The perspectives

### Scenario walk

Take each main use and walk it through the design step by step: which part acts, with which data, and what it hands on.
Note every step the design does not answer.
A design that reads well as a description often has no answer for the third step of its own main use.

### Failure

Assume the design was built, a year passed, and it failed.
Before rereading the document, write the most likely reasons, one list per area: load and growth of data, partial failure of a dependency, migration from what exists today, daily operation, misuse.
Then look for each reason in the document.
A reason the document does not address is a candidate.

### Consumer

Add when the design defines an interface.

Write the code or the request a consumer would write for the main uses, from the interface exactly as specified.
Count the concepts and steps the consumer needs.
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
- Does the reason given for the choice still hold if one stated assumption is wrong? A decision that flips when one assumption moves is a sensitivity point; report it even when the decision is sound.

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

1. **Quote and location**: the verbatim passage with `path § heading`. For something missing: which sections were searched, and for what.
2. **Condition**: the scenario or situation in which the design fails.
3. **What it breaks**: the goal, requirement or constraint, quoted from the document or stated by the user.
4. **Consequence**: what happens if it is built as written.

A candidate that cannot name what it breaks is not a finding.

## Questions are not findings

When a candidate rests on a requirement that is stated nowhere, it is a question for the author.
List it under "Questions for the author" with why the answer matters.
Do not present a guess about an unstated requirement as a defect.

## Outputs only a design review has

Besides findings, report:

- **Non-risks**: decisions that were examined and found sound, one line each with the reason. They tell the next reviewer what need not be examined again.
- **Sensitivity points**: decisions that depend on one assumption.
- **Questions for the author**.

Anchors for the record take the form `docs/design/loans.md § Renewal limits`.

## Sibling sweep and refutation in a design

- **Sweep**: a gap found in one interface, flow or section is looked for in the others of the same kind.
- **Refute**: search the rest of the document, the documents it links, and the existing system for the answer. Many candidates are answered two sections later, or by something that already exists.

## Example of one candidate

```text
Candidate from the Scenario walk
Root cause:  The design sets a renewal limit and does not say which part enforces it.
Quote:       "A loan can be renewed at most three times."
             (docs/design/loans.md § Renewal limits)
Absent:      Searched § Renewal flow, § API and § Data model for where the
             count is stored or compared; found neither.
Condition:   A fourth renewal request arrives through the API.
Breaks:      Goal 2: "No loan stays out longer than twelve weeks."
Consequence: Built as written, each part can assume another one enforces the limit.
Class:       limit-without-owner
```
