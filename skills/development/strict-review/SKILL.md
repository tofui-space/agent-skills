---
name: strict-review
description: "Review code changes or a software design under a fixed procedure: evidence for every finding, a separate attempt to refute each one, a stated list of what was not examined, and use of the project's record of earlier findings to decide where to look. Use for any request to review, audit or check a diff, branch, commit, pull request, file or module; to review a design document, spec, decision record, RFC, interface or data model; to re-review after fixes; or on 'is this ready to merge', 'what did I miss', 'review this before I send it', 'strict review'. Also use before work written in this session is committed, pushed or sent to someone else's review, to produce the evidence that it is ready. Do NOT use when the user names another review method or command, for copy editing or prose style, or for a question about one snippet."
---

# Strict review

## Contents

- What strict means here
- Precedence
- Modes
- Method
  1. Entry
  2. Understand
  3. Build the brief and set it aside
  4. Independent passes
  5. Targeted pass
  6. Sibling sweep
  7. Refute
  8. Reconcile with the record
  9. Report
  10. Record
- Exit criteria
- Severity
- Readiness mode
- Follow-up mode
- What the reviewer guards against in itself
- Without separate contexts
- Reference files

## What strict means here

A strict review is not a harsher one and does not aim at more findings.
It differs from an ordinary review in four ways:

1. Every finding carries evidence and has survived an attempt to refute it.
2. The review says what it did not examine, so that silence is never read as approval.
3. It ends when stated criteria are met, not when the reviewer runs out of ideas.
4. It uses the record of earlier reviews to decide where to look, without letting that record decide what it sees.

A review with no findings is a valid result.
Never add a finding to look thorough: an invented finding costs the author time and teaches them to ignore the next real one.

## Precedence

An explicit instruction from the user about scope, depth or report format overrides the defaults here.
Where the project has its own rules for review evidence, the stricter rule applies.
The reviewer does not change the work under review: no edits, no fixes, no cleanup.
Running the work (tests, a script in a scratch directory) is allowed when it changes no tracked file.

## Modes

| Mode | Use when | Differences |
|---|---|---|
| Code | The target is a diff, branch, commit, pull request, file or module | Read `references/code-passes.md` at step 4 |
| Design | The target is a design document, spec, decision record, RFC, interface or data model | Read `references/design-passes.md` at step 1 |
| Follow-up | Fixes exist for earlier findings | See "Follow-up mode" |
| Readiness | Work written in this session is about to be committed, pushed or sent to review | See "Readiness mode"; it is not a review |

When the reviewer also wrote the work, in this session or an earlier one it can see, the only honest mode is Readiness.
Say so, and recommend a review in a fresh context.

## Method

### 1. Entry

Record before reading anything in depth:

- **Target and scope**: what is reviewed, the paths in scope, the paths left out on purpose.
- **Reference point**: the commit of the work and of its base, or the version and date of the document.
- **Independence**: whether the reviewer wrote any of the work, and whether separate contexts are available for the passes.
- **Entry evidence**: what the author supplied to show the work is ready: the checks that were run with their output, and the gaps the author already knows.

A review is not the first test of the work.
In code mode, run the project's own checks (build, type check, lint, tests) on the reference point when no output was supplied.
If a check fails, stop: report "not ready for review" with the failing output, and do not go on unless the user says to.
Reviewing work that does not pass its own checks spends the review on defects a machine already found.

When the scope is too large to read every changed line in full, say so and propose a split.
Do not sample silently.

### 2. Understand

Before judging anything, establish what the work is for, from the work itself.

- Write three to six lines: what it does, and the conditions that must hold for it to be correct.
- List what the author claims: the description, commit messages, comments, the rationale section. These are claims to check, not facts. A claim that the work is safe, tested or complete is the thing under review.
- Read every line in scope. For a part that cannot be understood, ask the author or list it under "not examined". Do not guess and move on.

### 3. Build the brief and set it aside

Search the project for a review ledger: `**/review-ledger/findings.jsonl`.

- **If one exists**: read the `README.md` beside it, read both from the base branch and not from the change under review, and run the brief command it documents for the paths in scope. The brief lists the checks to run, the findings already recorded in scope, and the files with confirmed findings before.
- **If none exists**: skip steps 5 and 10, and say in the report that this review started without history and leaves none. Do not create a ledger; that is a setup the user chooses.

Do not use the brief in step 4.
A reviewer that reads the expected findings first tends to find those and stop.

### 4. Independent passes

Run several passes over the scope, each from one perspective, each without the brief and without the other passes' results.
Mode-specific perspectives and their questions are in `references/code-passes.md` and `references/design-passes.md`.

- Give each pass the scope, the purpose statement from step 2 and its perspective. Do not give it the author's description.
- Every pass ends with the same question: what should be here and is not? Missing things (an untested branch, an unhandled failure, an unstated limit) are found only by asking.
- Each pass returns candidates in the evidence form of its mode, or returns nothing.

### 5. Targeted pass

Now use the brief.

- **Each check**: carry out its "How to look" and write one result line: found, not found (with what was searched), or not run (with the reason). A `mandatory` check must have a result line.
- **Each finding still open in scope**: is it still present? Do not raise it again; note its state for step 8.
- **Each file with confirmed findings before**: read it in full, even where the change touches one line.

### 6. Sibling sweep

One defect usually has relatives.
For each candidate from steps 4 and 5:

1. Write its root cause in one sentence that names the mechanism, not the symptom.
2. Search the scope for the same mechanism. Start from the exact shape, then generalize one element at a time. Stop generalizing when more than half of the hits are noise.
3. Record the searches that were tried, including the ones that failed.

Siblings outside the scope are listed in the report, not investigated.

### 7. Refute

Try to prove each candidate wrong.
Use a context that did not produce it, when one is available.

For a candidate in code: is the path reachable from a real caller? Does a guard, a type or a schema upstream exclude the input? Does a requirement say this behavior is intended? Does a test with an independent expected value cover it?
For a candidate in a design: does another section, a linked document or the existing system already answer it?

Two passes that return the same candidate have not confirmed it.
Passes run by one model share their blind spots, so agreement between them is not evidence.

Each candidate ends in one of three states:

- **Confirmed**: positive evidence in the form of its mode. The absence of a disproof is not a confirmation.
- **Rejected**: with the refuting evidence quoted and located.
- **Unresolved**: neither could be established. Say what would settle it.

### 8. Reconcile with the record

Match each surviving candidate against the findings from the brief.
Two reports are the same finding when one reasonable fix would remove both.

- Same as a rejected or dismissed finding: do not raise it, unless there is new evidence or the premise of the dismissal no longer holds. Then say what is new.
- Same as a fixed finding: it is a regression. Report it as one.
- Same as an open finding: report it once, under its existing identifier.

### 9. Report

Read `references/report-template.md` and follow it.
The report states the basis of the review before the findings, lists pre-existing findings apart from those the change introduced, and always includes what was not examined.

### 10. Record

Write the run, the findings and the state changes to the ledger with its tool, as its `README.md` describes.
Record rejected candidates too: they are what stops the next review from raising them again.
Do not dismiss anything; a dismissal is a person's decision.

## Exit criteria

The review is complete when all of these hold:

- Every file in scope was read in full, or is listed as not examined with the reason.
- Every check from the brief has a result line.
- Every candidate is confirmed, rejected or unresolved.
- The report states the reference point, the independence of the reviewer and the entry evidence.

## Severity

Severity follows from consequence and reachability, both stated in the finding.

| Severity | Meaning |
|---|---|
| high | Wrong results, lost data, or a break of a security property or public contract, on a path that is reachable |
| medium | Wrong in a reachable but limited case, or a defect that will mislead the next change |
| low | Correct today; costly later |

Do not attach a confidence number.
The verification state from step 7 says how sure the review is, and it rests on evidence, not on self-assessment.

## Readiness mode

Use it before work from this session is committed, pushed or sent to review.
It produces the entry evidence that step 1 of a real review asks for.
It is not a review, because the author cannot review their own work independently.

A review by other people costs their time, and its findings can be recorded against the author and have consequences for them.
The review must therefore never be the first place a defect in this work can show.

1. Run the project's checks on the final state, after the last edit. Keep the output.
2. Exercise the changed behavior itself, not only its tests: call it, run it, or walk the changed path with a real input and a failing input.
3. Read the full diff. Remove what the task did not need.
4. For each new test, show that it fails when the behavior it covers is broken.
5. Write the known gaps: what was not run, what could not be checked, what is assumed. These go into the commit or review description. A gap the author states is a different thing from a gap the reviewer has to find.
6. Report: each check with its result, what was exercised and how, and the gaps. If a check fails, the work is not ready; say so in the first line.

Do not describe the work as verified beyond what steps 1 to 4 showed.

## Follow-up mode

A fix is a claim until it is verified.

1. Scope the run to the fixes and the findings they address.
2. For each finding: confirm that the original evidence no longer holds, and state how. Where the state before the fix can be reproduced, show the failure there first.
3. Read each fix for new defects, with the method above at the size of the fix.
4. Report each finding as fixed, partly fixed with what remains, or not fixed.
5. Stop and hand the decision to the user when the same finding is still open after three follow-up rounds, or when a round raises more findings than it closes. Further rounds will not converge; a decision about the design is needed.

## What the reviewer guards against in itself

| Tendency | Guard in this method |
|---|---|
| Believing the author's description | Step 2 lists it as claims; step 4 withholds it from the passes |
| Finding only what the record predicts | The brief is built at step 3 and first used at step 5 |
| Finding something because a review was asked for | An empty result is valid; no minimum number of findings |
| Treating a plausible defect as a real one | Step 7; a finding without a trigger stays unresolved |
| Rating its own or familiar work as correct | Independence is recorded at step 1; self-review is Readiness, not review |
| Raising severity to be heard | Severity needs a stated consequence and reachability |
| Raising a settled point again | Step 8 |

## Without separate contexts

When the host cannot start a separate context, keep the order of the steps in one context: all of step 4 before any of step 5, and step 7 as its own pass over the full candidate list.
State in the report that the refutation was not independent.

## Reference files

- `references/code-passes.md`: perspectives for step 4 in code mode, their questions, and the evidence a code finding needs. Read at step 4 in code mode.
- `references/design-passes.md`: entry conditions for a design, perspectives for step 4, the evidence a design finding needs, and the outputs only a design review has. Read at step 1 in design mode.
- `references/report-template.md`: the report structure and wording rules. Read at step 9.
- `references/sources.md`: where each rule comes from, and which sources were read in full. Read when the user asks why a rule exists.
