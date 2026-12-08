---
wrap-session: handoff
session: strict-review-skills (1/2)
date: 2026-12-08
previous: none
---
# strict-review-skills, part 1

## Goal

Turn research on code review and design review methods into two or more agent skills.
Reviews must get stricter over time: each one uses the record of earlier reviews, inside and outside the project, to anticipate findings.
Done means: both skills are fixed after their trial runs, validated, sealed, reviewed and recorded in `WORKBENCH.md`.

## State

- Done: research report written (five strands, each source labeled Read or Summary): `research/review-methods.md`.
- Done: two skills drafted in `skills/development/`: `strict-review` (modes Code, Design, Follow-up, Readiness) and `findings-ledger` (a project record of findings and checks, with the tool `scripts/ledger.py`).
- In progress: fixes from the three friction logs. None is made yet.
- Done: both skills have entries in `WORKBENCH.md` § In flight.
- Checked on 2026-12-08: `quick_validate` valid and `privacy_scan` clean for both skills (no denylist loaded). Not done: seal report, `skill-final-review`.
- Done: three trial runs on small fixture projects, each with a report and a friction log. The code trial reported every seeded defect and the design trial 5 of 7. In each trial one finding does not count, because a worked example in the skill describes it.
- Committed and pushed on 2026-12-08 to branch `claude/gifted-hypatia-iovmlo`, after the user approved it. No pull request exists; the user did not ask for one.

## Next steps

1. Read the three trial files in `docs/handoffs/2026-12-08-strict-review-skills-1-trials/`. The item numbers below refer to their friction logs.
2. Fix `skills/development/findings-ledger/scripts/ledger.py` (ledger trial):
   - `--date` works only before the subcommand and is not documented (1).
   - A check result `not-run` is refused without `searched`; accept a reason for it (10).
   - `counters` and `learn` do not count a regression (20).
   - A review that raises a closed finding again leaves no trace; add a counter or an event (6).
   - A miss replaces the old `Status note` line; keep the old line (14).
   - A miss that no earlier run covered still counts as `missed` (19). Coverage ignores run dates and commits (17).
   - `raise` for a miss does not print the covering runs, but the skill says it does (12).
   - `run-end` accepts a run that reports no result for a `mandatory` check (10).
   - No event records when `learn` last ran (25).
3. Fix the `findings-ledger` text (`SKILL.md`, `assets/README.md`, `references/learning.md`):
   - Define "entry evidence" and `--independent`; say what to record when an imported review does not state them (2, 7, 8).
   - Look up existing class keys with `ledger.py counters`, not only in `checks.md` (4). Match by class as well as by path (5).
   - Miss task: say who verifies, whether matching applies, and what to do when the check block is already complete and `mandatory` (13, 15).
   - "Outcome" has two definitions (21). "Tighten" is promised and not defined (23). Say whether a `candidate` block may be written without asking (22).
4. Fix `strict-review` design mode (`SKILL.md`, `references/design-passes.md`, `references/report-template.md`):
   - Replace the worked example in `design-passes.md`. It describes the same defect that the design fixture contains, so the trial cannot show that the method finds that defect (32).
   - Give a place in the report to a gap that breaks no stated goal (no rollback, no "leave it as it is" option). The trial turned one into a question and dropped the other (11).
   - Design mode has no meaning for: entry evidence (5), "the change" and pre-existing findings (22), "do not give the author's description" (7), the existing code read as evidence (21).
   - Make the finding block match the design evidence form (14). Say that a recorded search that found nothing is evidence for a missing part (15). Omit `Class` when there is no ledger (16).
   - Say that one context also loses the independence of the passes, not only of the refutation (2). The pre-mortem needs a context that has not read the document (3).
   - Add: a rule for a small scope (10), severity wording for a design (17), one rule for how to split findings (19), "leaves the working tree as it was" (26), an evidence standard for non-risks (28).
5. Fix `strict-review` code mode and the shared steps (code trial):
   - Replace the example in `references/code-passes.md` and the example check block in `findings-ledger/assets/README.md`. Both describe the regression that the code fixture contains (3).
   - In one context: write the brief to a file and open it at step 5; say that the passes are not independent and that the author's description cannot be withheld (1, 17, 19).
   - Step 10 writes ledger files into the branch under review, against "changes no tracked file". Say on which branch the record is written and who commits it (5). Give a procedure for reading the ledger from the base branch (4).
   - The entry check does not compare the list of tests with the base, so a deleted test is not seen (7).
   - Step 9 needs finding identifiers that exist only after step 10 (10).
   - No ledger state or field for: an unresolved item's "what would settle it" (11), new evidence on a regression (12), a pass question that gave no candidate (16), the searches of the sibling sweep (20), a stale location in a closed entry (23).
   - `set` stores keys it does not know (12). The tool cannot print a finding in the report's form, so the content is written twice (28).
   - The "same finding" rule differs between `report-template.md` and the ledger README (13). Class keys are invented freely; point to the existing keys before naming (24).
6. Run the trials again on fixtures the skill examples do not describe.
7. From `skills/tofui/tofui-skill-creator`, run `scripts.quick_validate` and `scripts.privacy_scan` on both skills (`python -m <module> ../../development/<skill>`). Give the one-line seal report.
8. Ask the user: `Run skill-final-review on strict-review now? (yes/no)`, then the same for `findings-ledger`. Do not run it unasked.
9. Update both `WORKBENCH.md` entries when a stage closes. Move an item from "not confirmed by the author" to **Decided** only after the user confirms it.

## Open and unverified

- [tentative] Design choices made by the agent and not confirmed by the user. Verify by asking the user.
  - Two skills, not three: code and design reviews share the same ten steps, and the user's skill listing is already over its size budget.
  - No forced minimum number of findings. No confidence number per finding.
  - Ledger format: `checks.md` in Markdown, `findings.jsonl` and `runs.jsonl` as append-only event logs, default directory `docs/review-ledger/`.
  - `strict-review` never names `findings-ledger`; it looks for `**/review-ledger/findings.jsonl`. Reason: the house rule that a skill must stand alone.
  - Software design only; UI design review is not covered.
  - Review gaming (using review as trial and error) is handled by Readiness mode in `strict-review`. `fail-early` got no pre-commit or pre-push check.
- [tentative] The rule "a miss in a covered place makes the class's check `mandatory`" has no source; it is this work's own design. No trial tested whether it prevents a later miss.
- [tentative] The research report could not read many primary sources: the network policy blocked `arxiv.org`, `docs.github.com` and several vendor sites. Items labeled Summary rest on search results. Verify by reading the sources from a network that allows them.
- [tentative] This session was compacted once; items that no file confirms rest on the summary.
- [tentative] Separate topic: a local Claude Code session does not load the user's development skills. Likely cause: the skill listing is over its budget (35 skills, about 30,000 description characters). Waiting for the user to say whether the skills appear in `/skills`.

## Lessons

- Do not narrow a broad goal to one small fix. The user stopped the session for this: the agent had reduced the goal to one hook in `fail-early`.
- The user asked for short, simple answers and for direct criticism, not cautious wording.

## Context index

| What | Where | Load when |
|---|---|---|
| Review skill: method, modes, exit criteria | `skills/development/strict-review/SKILL.md` | changing or running the review method |
| Review passes and evidence forms | `skills/development/strict-review/references/code-passes.md`, `design-passes.md` | changing a pass or an example |
| Ledger skill: tasks Record, Triage, Follow-up, Miss, Learn | `skills/development/findings-ledger/SKILL.md` | changing how findings are recorded |
| Ledger tool: states, required fields, commands | `skills/development/findings-ledger/scripts/ledger.py`, `assets/README.md` | fixing the tool |
| Learning rules and risks of a growing record | `skills/development/findings-ledger/references/learning.md` | changing thresholds or check wording |
| Ledger trial: report and 28 friction items | `docs/handoffs/2026-12-08-strict-review-skills-1-trials/ledger-trial.md` | Next steps 2 and 3 |
| Design trial: report and 32 friction items | `docs/handoffs/2026-12-08-strict-review-skills-1-trials/design-trial.md` | Next step 4 |
| Code trial: report and 28 friction items | `docs/handoffs/2026-12-08-strict-review-skills-1-trials/code-trial.md` | Next step 5 |
| Research report; sections 6 and 7 hold the first proposal (three skills), now replaced | `research/review-methods.md` | checking a source or a method |
| State and choices of both skills | `WORKBENCH.md` § strict-review, § findings-ledger | resuming or landing either skill |
