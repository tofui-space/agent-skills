---
name: strict-review
description: "Strict, evidence-based review of code changes or a software design. Use for any request to review, audit or check a diff, branch, commit, pull request, file or module; to review a design document, spec, decision record, RFC, API or module interface, or data model; to re-review after fixes; or on 'is this ready to merge', 'what did I miss', 'review this before I send it', 'strict review'. Also use before work written in this session is committed, pushed or sent to someone else's review, to produce the evidence that it is ready. Do NOT use when the user names another review method or command, for copy editing or prose style, for a question about one snippet, for visual or UI design, for a requirements interview on a spec still being written, or to review an agent skill or prompt file."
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
  8. Reconcile with the ledger
  9. Record
  10. Report
- Exit criteria
- Severity
- What may block
- Follow-up mode
- Without separate contexts
- Reference files

## What strict means here

A strict review is not a harsher one and does not aim at more findings.
It differs from an ordinary review in five ways:

1. Every finding carries evidence and has survived an attempt to refute it.
2. The review says what it did not examine, so that silence is never read as approval.
3. It ends when stated criteria are met, not when the reviewer runs out of ideas.
4. It uses the project's review ledger, when there is one, to decide where to look, without letting the ledger decide what it sees.
5. It blocks work only for what the work causes, and it keeps to the positions it has already taken.

A review with no findings is a valid result.
Never add a finding to look thorough: an invented finding costs the author time and teaches them to ignore the next real one.

## Precedence

An explicit instruction from the user about scope, depth or report format overrides the defaults here.
Where the project has its own rules for review evidence, the stricter rule applies.
Against other skills: this skill governs the method and the report's sections; a skill that shapes prose governs the wording around them. Verdicts from a skill that judges whether tests can fail are added to the candidate list after step 4, marked with their source, and go through steps 6 and 7. No tool is installed for another skill without the user's yes.
In Code, Design and Follow-up mode the reviewer does not change the work under review: no edits, no fixes, no cleanup. When the user also asked for fixes, make them after the report is delivered, as a separate task; checking them is Follow-up mode.
Running the work (its tests, a script in a scratch directory) is allowed when it leaves the working tree as it was: no changed file and no new one. Switch off caches that write into the tree, such as Python bytecode, or run a scratch copy. In design mode the same holds for the existing system the design describes.
Before running a project command or exercising behavior, read its configuration. Ask first when it names a database, a service address, a package registry or credentials, or when you cannot tell; writes to a scratch copy, temporary directories and caches outside the tree do not count. Never run deploy, release or publish steps.
In Code, Design and Follow-up mode, the only write to the repository is the ledger entry at step 9. It goes to a checkout of the base branch, as the ledger's `README.md` describes, never into the work under review.

**A suspicion the user names** (a suspected defect or cause) is checked in every mode, and the first line of every report gives its state: confirmed (with the identifier), ruled out (with the refuting evidence), unresolved (with what would settle it) or untested (with the reason). In a review, step 1 checks it before the project commands run, and the report gives its state after step 7. In Readiness, check it before step 1 of `references/readiness.md`. Check it as far as reading or running the code it names allows.

## Modes

| Mode | Use when | Differences |
|---|---|---|
| Code | The target is a diff, branch, commit, pull request, file or module | Read `references/code-passes.md` at step 4 |
| Design | The target is a design document, spec, decision record, RFC, API or module interface, or data model | Read `references/design-passes.md` at step 1 |
| Follow-up | The user asks for a re-review after fixes to earlier findings | See "Follow-up mode" |
| Readiness | Work written in this session is about to be committed, pushed or sent to review | Read `references/readiness.md`; it is not a review |

When the reviewer wrote all of the work, in this session or an earlier one it can see, the only honest mode is Readiness (`references/readiness.md`): say so, and recommend a review in a fresh context.
When it wrote part of the work, review the rest, and check its own part with Readiness steps 1, 2, 4 and 5 only (`references/readiness.md`), without edits: changes wait until the report is delivered. Say in the basis which part is which, and put its own part's gaps there.
As the one exception to the first line, a follow-up on fixes the reviewer made itself runs the Follow-up steps, and is recorded as not independent.

## Method

### 1. Entry

Record before reading anything in depth; the one exception is the code a suspicion of the user names.
In design mode, read only the header and the sections that state goals, non-goals, constraints, the decision and the main uses. When no section states one of these, look for it in the headings only; the rest waits for step 2.

- **Target and scope**: what is reviewed; the paths in scope; the paths left out on purpose; the paths read only as evidence, such as an unchanged definition the scope depends on, or the existing system a design describes. For a change, the scope is the diff from its merge base with the target branch to the work's commit. List its commits (`git log --oneline <base>..<work>`); when the list holds commits that are not the work's, such as a stale base or a merge of the target branch, correct the base before going on. Read files at the work's commit (`git show <commit>:<path>`, or a worktree of it), never from a working tree that holds other changes.
- **Reference point**: the commit of the work and of its base. For a document: its version and date, the commit it was read at, and the commit of the existing system it is compared with; say when the document's date and the commit disagree.
- **Independence**: whether the reviewer wrote any of the work, and whether separate contexts are available: a tool that starts a fresh agent which can open and search the files in scope where they are. An agent in another container, or one given a pasted copy, does not count: it cannot search beyond what it was given. Without such a tool, read "Without separate contexts" now.
- **A named suspicion**: record it, then check it now, before the project commands run: read, and where it can be run, run only the code it names. The result is provisional; from here on the suspicion is a candidate like any other. With separate contexts, keep the suspicion and this result out of the passes' instructions.
- **Entry evidence**: in code mode, the output of the project commands that the author supplied: present when it covers every project command, absent when it covers none or only some (say which), or failed. A statement such as "fully tested" is a claim, not output. In design mode, the entry conditions in `references/design-passes.md`.

A review is not the first test of the work.
In code mode, run the project commands on the commit of the work when no output was supplied: the tests, lint and build the project itself names in its continuous integration configuration, contribution guide, README or package scripts. Do not add tools the project does not configure.
If a project command fails, run it on the base in a separate worktree (`git worktree add --detach`). When the same tests or rules fail there with the same messages, record it in the basis as a pre-existing failure and go on. Otherwise stop: report "not ready for review" with the failing output, and do not go on unless the user says to.
Reviewing work that does not pass its own project commands spends the review on defects a machine already found.

In code mode, also compare the tests at the base and in the work: list each test the change removes, skips or weakens.
Passing project commands cannot show a test that no longer exists; each one listed is a candidate for step 4.

When the scope is too large to read every changed line in full, say so and propose a split.
Do not sample silently.

### 2. Understand

Before judging anything, establish what the work is for, from the work itself.

- Write three to six lines: what it does, and the conditions that must hold for it to be correct.
- List what the author claims: the description, commit messages, comments, the rationale section. These are claims to check, not facts. A claim that the work is safe, tested or complete is the thing under review. The report's basis says which claims held.
- Read every line in scope. For a part that cannot be understood, ask the author or list it under "Not examined". In design mode, do not stop to ask: a part that turns on an unmade decision becomes a question for the author in the report. When the part is unclear because it allows two readings that give different results, that ambiguity is itself a candidate. Do not guess and move on.

### 3. Build the brief and set it aside

Search the project for a review ledger: `**/review-ledger/findings.jsonl`.
Leave the ledger's directory out of every other search until step 5; its files name the expected findings.
In design mode, the base branch is the one the document will be merged into, normally the default branch.

- **If one exists**: read the `README.md` beside it. It says how to read the ledger as it is on the base branch, not as the change under review left it. Run the brief command it documents, for the paths in scope, and save the output to a file in a scratch directory without reading it. It is opened at step 5.
- **If none exists**: skip steps 5, 8 and 9, and say in the report that this review started without history and leaves none. Do not create a ledger; that is a setup the user chooses.

Do not use the brief in step 4.
A reviewer that reads the expected findings first tends to find those and stop.

### 4. Independent passes

Run several passes over the scope, each from one perspective, each without the brief and without the other passes' results.
Mode-specific perspectives, their questions, and which to run on a small scope are in `references/code-passes.md` and `references/design-passes.md`.

- Give each pass the scope, the purpose statement from step 2 and its perspective. In code mode, do not give it the author's description: a pass that reads the author's account tends to confirm it. In design mode the document is the author's description, so nothing is withheld; its claims are read as claims.
- Every pass ends with the same question: what should be here and is not? Missing things (an untested branch, an unhandled failure, an unstated limit) are found only by asking.
- A pass returns candidates as short notes: the quote, its location, and one line on what goes wrong. The full evidence form is written once, for the candidates that step 7 confirms or leaves unresolved: in the ledger at step 9, or in the report when there is no ledger.

### 5. Targeted pass

Now open the brief, read `references/ledger.md`, and carry out its step 5: a result line for every check, the state of every earlier finding in scope, and a full read of every file with confirmed findings before.

### 6. Sibling sweep

One defect usually has relatives.
For each candidate from steps 4 and 5:

1. Write its root cause in one sentence that names the mechanism, not the symptom.
2. Search the scope for the same mechanism. Start from the exact shape, then generalize one element at a time. Stop generalizing when more than half of the hits are noise. In a design, look in the other interfaces, flows or sections of the same kind; when there are none, say so.
3. Keep each search with what it found, including the ones that found nothing. They go into the finding's "Siblings searched" line.

A sibling at another anchor, as step 8 defines it, is its own candidate; a place that only relies on the mechanism goes in "Siblings searched".
Siblings outside the scope are listed in the report with how far each was checked, and not investigated further.

### 7. Refute

Try to prove each candidate wrong.
Use a context that did not produce it, when one is available.

For a candidate in code: is the path reachable from a real caller? Does a guard, a type or a schema upstream exclude the input? Does a requirement say this behavior is intended? Does a test with an independent expected value cover it?
For a candidate in a design: does another section, a linked document or the existing system already answer it?

Two passes that return the same candidate have not confirmed it.
Passes run by one model share their blind spots, so agreement between them is not evidence.

Each candidate ends in one of three states:

- **Confirmed**: positive evidence in the form of its mode. For something missing, the positive evidence is a recorded search that could have found it and did not. Failing to refute a candidate does not confirm it.
- **Rejected**: with the refuting evidence quoted and located. For a candidate that depends on something existing (a caller, a thread, a requirement), the refuting evidence is a recorded search that could have found it and did not.
- **Unresolved**: a fact needed for either could not be established. Say what would settle it.

A candidate can also end as a question for the author, when it turns on a decision nobody has made, such as a trade-off ("What may block", question 3). Design mode adds the end state "gap"; `references/design-passes.md` defines both for a design.

Then test every confirmed candidate that would block with the four questions in "What may block". Their answers decide the section it goes to and whether it blocks, and steps 8 and 9 use them: a pre-existing finding is recorded with `pre_existing`.

### 8. Reconcile with the ledger

Match every candidate from step 7, rejected ones included, against the findings from the brief.
A matched candidate is recorded on the existing finding (a note, a raised-again note or a state change) and is never raised as a new one.
Two reports are the same finding when they name the same mechanism (the same missing or wrong step, on the same data) at the same anchor: `path#symbol` in code, `path § heading` in a document.
The anchor is where the mechanism is stated: the code that does it, or the section that decides it. A place that only uses or inherits it (a caller of the faulty function, a section that relies on another section's rule) is not another anchor. Several places inside one anchor are one finding with several evidence lines.
The same mechanism stated at another anchor is a separate finding of the same class; its root cause names the first one.

How each kind of match is reported, and what step 9 records for it, is in `references/ledger.md`.

### 9. Record

Write the run, the findings and the state changes with the ledger's tool, as its `README.md` describes, in the place it names for the base branch.
Leave the changes uncommitted and tell the user where they are; committing the ledger is the user's decision.

What to record for each finding, rejected and unresolved candidates included, is in `references/ledger.md`.

### 10. Report

Read `references/report-template.md` and follow it.
When the ledger's tool prints findings as report blocks, use that output for the finding blocks.
The report states the basis of the review before the findings, lists pre-existing findings apart from those the change introduced, and always includes what was not examined.

## Exit criteria

The review is complete when all of these hold:

- Every file in scope was read in full, or is listed as not examined with the reason.
- Every check from the brief has a result line.
- Every candidate is confirmed, rejected, unresolved or a question for the author; in design mode, it may also be a gap.
- Every finding that would block passed the four questions in "What may block".
- The report states the reference point, the independence of the reviewer, whether the passes ran in separate contexts, and the entry evidence.

## Severity

Severity follows from consequence and reachability, both stated in the finding, so that severity cannot be raised to be heard.

| Severity | Code | Design |
|---|---|---|
| high | Wrong results, lost data, or a break of a security property or public contract, on a path an input reaches today | Built as written, a stated goal or constraint fails in a main use or in the normal flow |
| medium | Wrong in a reachable but limited case; a defect that will mislead the next change; or a path no input reaches today that the work says will be used | Fails in a limited case; or two readings of the document give different results, so the builder must guess |
| low | Correct today; costly later | Correct as written; costly to change later |

When part of a consequence depends on an unresolved item, rate the finding by the part that is confirmed, and state the rest as an inference that names the unresolved item.
An unresolved or rejected candidate carries the severity it would have if confirmed, so that the reader can weigh what settling it is worth and the ledger can record it.

Do not attach a confidence number.
The verification state from step 7 says how sure the review is, and it rests on evidence, not on self-assessment.

## What may block

A finding blocks the work only when the work is the reason for it.
A block the author could not have avoided costs a round of work and teaches the author to argue with reviews instead of reading them.

At the end of step 7, test every finding that would block (a confirmed high, or a medium where mediums block) with these four questions.
A finding that fails one is still reported, in the section the question names, and the verdict does not count it as blocking.

1. **Does the change cause it?** Take the same trigger to the base, in a separate worktree. When the same consequence occurs there, the defect is pre-existing: it goes under "Pre-existing findings" and does not block. What the change adds to it (a path the change makes reachable, a consequence it makes worse) is reported under Findings as a finding of the change that names the pre-existing one, and blocks by its severity. A new place the change copies the defect to is a new anchor, so it is a new finding of the change (step 8).
2. **Is it in the work?** Its evidence lies in the diff between the base and the work's commit, or in code that diff newly reaches. For something missing, the work must be what needs it: a new path without handling, not an old one. Evidence found only in uncommitted changes or another branch goes under "Outside the scope".
3. **Could the author have avoided it?** Some implementation that meets the stated requirements avoids it, so "A fix must" names a condition that can hold. When every reasonable option draws the same objection, it is a trade-off: a question for the author, with the choice to make; in a design it can also be a sensitivity point. When a stated requirement picks one side, the other side is a finding.
4. **Does it agree with what this review and earlier reviews of this work said?** Two findings whose "A fix must" lines cannot both hold become one finding or a question for the author. An earlier position is an explicit statement on the same point: a finding rejected or dismissed, a non-risk, an accepted trade-off, an answered question, or a change an earlier round asked for. An earlier round's silence is not a position. A finding that reverses an earlier position is raised only with evidence that position did not have, or when a premise it rested on no longer holds. It names the earlier position and what is new, says that the review changed its position, and then blocks as its severity says. Otherwise it does not block and is not raised as a new finding: list it under "Earlier findings in scope", with the earlier position and the evidence, as a decision the user may reopen.

Questions 1 and 2 apply only to a change: a review of a file, a module or a design at one commit, with no change, skips them. For a revision of a design reviewed before, they ask whether the revision causes the finding.

## Follow-up mode

A fix is a claim until it is verified.

1. Scope the run to the fixes and the findings they address.
2. For each finding: confirm that the original evidence no longer holds, and state how. Where the state before the fix can be reproduced, show the failure there first.
3. Read each fix for new defects, with the method above at the size of the fix. A defect in code the earlier round reviewed and the fixes did not touch is that round's miss: report it under its own heading, marked as missed by the review. For "What may block", its base is the base of the change the earlier round reviewed, not the state before the fixes, and it is not a reversal under question 4. It blocks when it is high and passes the other questions, and it does not count in the tally of step 5 below.
4. Report each finding as fixed, partly fixed with what remains, or not fixed.
5. Stop and hand the decision to the user when the same finding is still open after three follow-up rounds, or when a round raises more findings than it closes. Further rounds will not converge; a decision about the design is needed.

## Without separate contexts

When the host cannot start a separate context, every step runs in one context, and two kinds of independence are lost: that of the passes from each other, and that of the refutation from the passes.
Keep what can be kept:

- Keep the order: all of step 4 before any of step 5, and step 7 as its own pass over the full candidate list.
- Save the brief to a file at step 3 and open it only at step 5.
- Run each pass as its own read of the scope with its own questions. Do not skip a part of the scope because an earlier pass already found something there.
- The author's description was read at step 2 and cannot be withheld. Read it as claims.

State in the report's basis that the passes and the refutation ran in one context, that neither was independent, and that the passes saw the author's description and any suspicion the user named.

## Reference files

- `references/code-passes.md`: perspectives for step 4 in code mode, which to run on a small scope, their names for the ledger, and the evidence a code finding needs. Read at step 4 in code mode.
- `references/design-passes.md`: entry conditions for a design, perspectives for step 4, the evidence a design finding needs, the end states and outputs only a design review has. Read at step 1 in design mode.
- `references/ledger.md`: steps 5, 8 and 9 in detail: the targeted pass, how each match with the ledger is reported, and what is recorded. Read at step 5 when step 3 found a ledger.
- `references/readiness.md`: Readiness mode. Read when Modes sends work there: the table, or the authorship rules under it.
- `references/report-template.md`: the report structure, the finding blocks for code and design, and the wording rules. Read at step 10.
- `references/sources.md`: where each rule comes from, and which sources were read in full. Read when the user asks why a rule exists.
