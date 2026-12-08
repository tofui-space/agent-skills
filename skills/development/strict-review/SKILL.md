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
- Readiness mode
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

**A suspicion the user names** (a suspected defect or cause) is checked in every mode, and the first line of every report gives its state: confirmed (with the identifier), ruled out (with the refuting evidence), unresolved (with what would settle it) or untested (with the reason). In a review, step 2 checks it and the report gives its state after step 7. When a review stops before step 2, and in Readiness, check it on its own first, as far as reading or running the named code allows.

## Modes

| Mode | Use when | Differences |
|---|---|---|
| Code | The target is a diff, branch, commit, pull request, file or module | Read `references/code-passes.md` at step 4 |
| Design | The target is a design document, spec, decision record, RFC, API or module interface, or data model | Read `references/design-passes.md` at step 1 |
| Follow-up | The user asks for a re-review after fixes to earlier findings | See "Follow-up mode" |
| Readiness | Work written in this session is about to be committed, pushed or sent to review | See "Readiness mode"; it is not a review |

When the reviewer wrote all of the work, in this session or an earlier one it can see, the only honest mode is Readiness: say so, and recommend a review in a fresh context.
When it wrote part of the work, review the rest, and check its own part with Readiness steps 1, 2, 4 and 5 only, without edits: changes wait until the report is delivered. Say in the basis which part is which, and put its own part's gaps there.
As the one exception to the first line, a follow-up on fixes the reviewer made itself runs the Follow-up steps, and is recorded as not independent.

## Method

### 1. Entry

Record before reading anything in depth.
In design mode, read only the header and the sections that state goals, non-goals, constraints, the decision and the main uses. When no section states one of these, look for it in the headings only; the rest waits for step 2.

- **Target and scope**: what is reviewed; the paths in scope; the paths left out on purpose; the paths read only as evidence, such as an unchanged definition the scope depends on, or the existing system a design describes. For a change, the scope is the diff from its merge base with the target branch to the work's commit. List its commits (`git log --oneline <base>..<work>`); when the list holds commits that are not the work's, such as a stale base or a merge of the target branch, correct the base before going on. Read files at the work's commit (`git show <commit>:<path>`, or a worktree of it), never from a working tree that holds other changes.
- **Reference point**: the commit of the work and of its base. For a document: its version and date, the commit it was read at, and the commit of the existing system it is compared with; say when the document's date and the commit disagree.
- **Independence**: whether the reviewer wrote any of the work, and whether separate contexts are available: a tool that starts a fresh agent which can open and search the files in scope where they are. An agent in another container, or one given a pasted copy, does not count: it cannot search beyond what it was given. Without such a tool, read "Without separate contexts" now.
- **A named suspicion**: record it here; step 2 checks it. With separate contexts, keep it out of the passes' instructions.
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
- Then check the suspicion recorded at step 1, if any, as its own item and before any pass. The result is provisional: the suspicion is a candidate like any other from here on, and the report gives its state after step 7.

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

Now open the brief.

- **Each check**: carry out its "How to look" and write one result line: found, not found (with what was searched), or not run (with the reason). A `mandatory` check must have a result line.
- **Each finding still open in scope**: is it still present? Do not raise it again; note its state for step 8.
- **Each closed finding in scope**: does the premise of its rejection or dismissal still hold? When its evidence has moved, say in the report where it is now. Add a note to the ledger only when the base branch moved it; a move made by the change under review is not on the base yet.
- **Each file with confirmed findings before**: read it in full, even where the change touches one line.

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

Design mode adds two end states, "question for the author" and "gap"; `references/design-passes.md` defines them.

### 8. Reconcile with the ledger

Match every candidate from step 7, rejected ones included, against the findings from the brief.
A matched candidate is recorded on the existing finding (a note, a raised-again note or a state change) and is never raised as a new one.
Two reports are the same finding when they name the same mechanism (the same missing or wrong step, on the same data) at the same anchor: `path#symbol` in code, `path § heading` in a document.
The anchor is where the mechanism is stated: the code that does it, or the section that decides it. A place that only uses or inherits it (a caller of the faulty function, a section that relies on another section's rule) is not another anchor. Several places inside one anchor are one finding with several evidence lines.
The same mechanism stated at another anchor is a separate finding of the same class; its root cause names the first one.

- Same as a rejected or dismissed finding: do not raise it, unless there is new evidence or the premise of the decision no longer holds. Then say what is new. Without either, list it under "Earlier findings in scope" as raised again and not reported.
- Same as a fixed finding: when the candidate is confirmed, it is a regression. Report it under Findings with its existing identifier, marked as a regression, with the evidence as it is now. When it is unresolved, list it under Unresolved, and add a note to the fixed finding at step 9.
- Same as an open finding: report it once, under its existing identifier. At step 9, move it to `confirmed` or `rejected` with this review's verification; an unresolved candidate leaves it open with a note.

### 9. Record

Write the run, the findings and the state changes with the ledger's tool, as its `README.md` describes, in the place it names for the base branch.
Leave the changes uncommitted and tell the user where they are; committing the ledger is the user's decision.

- Give each finding every field the report needs (trigger, what did not prevent it, the searches, what a fix must do), so that the report's finding blocks can be printed from the ledger.
- Before naming a class, list the keys already in use and reuse one whose root cause pattern fits.
- Record rejected candidates that match no finding too: they are what stops the next review from raising them again. Record unresolved candidates that match no finding as open, with what would settle them.
- Record a closed finding this review raised again as the README describes, so the ledger counts it.
- Record the names of the passes as `references/code-passes.md` or `references/design-passes.md` gives them.
- Do not dismiss anything; a dismissal is a person's decision. Do not write or change checks; learning from the ledger is a separate task the user starts.

### 10. Report

Read `references/report-template.md` and follow it.
When the ledger's tool prints findings as report blocks, use that output for the finding blocks.
The report states the basis of the review before the findings, lists pre-existing findings apart from those the change introduced, and always includes what was not examined.

## Exit criteria

The review is complete when all of these hold:

- Every file in scope was read in full, or is listed as not examined with the reason.
- Every check from the brief has a result line.
- Every candidate is confirmed, rejected or unresolved; in design mode, it may also be a question or a gap.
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

Before the verdict, test every finding that would block (a confirmed high, or a medium where mediums block) with these four questions.
A finding that fails one is still reported, in the section the question names, and the verdict does not count it as blocking.

1. **Does the change cause it?** Take the same trigger to the base, in a separate worktree. When the same consequence occurs there, the defect is pre-existing and goes under "Pre-existing findings". It blocks only for what the change adds: a path the change makes reachable, a consequence it makes worse, or a new place it copies the defect to. The finding names that part.
2. **Is it in the work?** Its evidence lies in the diff between the base and the work's commit, or in code that diff newly reaches. For something missing, the work must be what needs it: a new path without handling, not an old one. Evidence found only in uncommitted changes or another branch goes under "Outside the scope".
3. **Could the author have avoided it?** Some implementation that meets the stated requirements avoids it, so "A fix must" names a condition that can hold. When every reasonable option draws the same objection, it is a trade-off: in code, list it under "Unresolved" with the choice the author has to make; in a design, it is a question for the author or a sensitivity point. When a stated requirement picks one side, the other side is a finding.
4. **Does it agree with what this review and earlier reviews of this work said?** Two findings whose "A fix must" lines cannot both hold become one finding or a question. A finding that reverses an earlier position (a request or an acceptance in an earlier round, a finding the ledger holds as rejected or dismissed) is raised only with evidence that position did not have, or when a premise it rested on no longer holds. It names the earlier position and what is new, says that the review changed its position, and then blocks as its severity says. Otherwise it is not raised: list it under "Earlier findings in scope" when the ledger holds the earlier position (step 8), and under "Raised and refuted" with the earlier position as the refuting evidence when it does not.

In design mode, questions 1 and 2 apply only to a revision of a design reviewed before; there they ask whether the revision causes the finding.

## Readiness mode

Use it before work from this session is committed, pushed or sent to review.
Skip it when the change touches no code, configuration or tests, or when the user says to commit without running anything; say which steps were skipped.
It produces the entry evidence that step 1 of a real review asks for.
Here the author checks its own work, so it may edit: step 3 removes what the task did not need. Inside a review of partly own work it does not edit (see Modes).
It is not a review, because the author cannot review their own work independently.

A review by other people costs their time, and its findings can be recorded against the author and have consequences for them.
The review must therefore never be the first place a defect in this work can show.

1. Run the project commands on the final state, after the last edit. Keep the output.
2. Exercise the changed behavior itself, not only its tests: call it, run it, or walk the changed path with a real input and a failing input.
3. Read the full diff. Remove what the task did not need.
4. For each new test, show that it fails when the behavior it covers is broken.
5. Write the known gaps: what was not run, what could not be checked, what is assumed. These go into the commit or review description. A gap the author states is a different thing from a gap the reviewer has to find.
6. Report: each project command with its result, what was exercised and how, and the gaps. If a command fails, the work is not ready; say so in the first line, after the state of any suspicion the user named. Do not commit, push or send it. When the failure is in this session's change, fix it and rerun from step 1, at most twice; otherwise, or after that, report the failure and ask. When the same tests or rules fail at the base with the same messages, run in a separate worktree, report the failure as pre-existing; it does not block.

Do not describe the work as verified beyond what steps 1 to 4 showed.

## Follow-up mode

A fix is a claim until it is verified.

1. Scope the run to the fixes and the findings they address.
2. For each finding: confirm that the original evidence no longer holds, and state how. Where the state before the fix can be reproduced, show the failure there first.
3. Read each fix for new defects, with the method above at the size of the fix. A defect in code the earlier round reviewed and the fixes did not touch is that round's miss: report it under its own heading, marked as missed by the review. It blocks only when it is high, and it does not count as raised by this round in step 5.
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
- `references/report-template.md`: the report structure, the finding blocks for code and design, and the wording rules. Read at step 10.
- `references/sources.md`: where each rule comes from, and which sources were read in full. Read when the user asks why a rule exists.
