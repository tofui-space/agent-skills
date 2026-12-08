# Second review pass: strict-review-rule-ousterhout (2026-12-08)

Fresh agent, on everything changed since `426cb6f`, after the token cuts. Every finding was checked against the files and applied; the tool fixes were tested in a scratch repository.

---

I found 20 defects. The four most serious are all in strict-review's new "What may block" section: as written, it can stop a confirmed high defect from blocking, or record it wrongly in the ledger. Nothing was edited, committed or pushed.

Paths below are short forms:
- SR = /home/user/agent-skills/skills/development/strict-review
- EC = /home/user/agent-skills/rules/development/expression-consistency.md
- DM = /home/user/agent-skills/rules/development/decorative-modules.md
- WW = /home/user/agent-skills/skills/development/what-would-john-ousterhout-do

Findings, most serious first. Category numbers (C1–C5) follow your list.

1. "It blocks only when it is high" (SR/SKILL.md:229) — C1. A follow-up round finds a high defect in code the earlier round reviewed and the fixes did not touch.
   - Follow-up step 1 scopes the run to the fixes, so the base is the commit before the fixes.
   - Question 1: the defect occurs at that base, so it is pre-existing. Question 2: it is not in the fixes' diff, so it goes under "Outside the scope". Question 4: it may count as reversing the earlier round's "acceptance".
   - All three say it does not block; step 3 says it blocks. Exit criteria require the questions, so the session either suppresses a high defect or breaks the exit criteria.
   - Fix: in step 3, say a miss is tested against the base of the change the earlier round reviewed, and that a miss is not a reversal under question 4.

2. "the defect is pre-existing and goes under "Pre-existing findings". It blocks only for what the change adds" (SR/SKILL.md:216) — C1. A pre-existing defect that the change makes worse or reachable gets three contradictory instructions:
   - Question 1 keeps it under Pre-existing findings and blocking for the added part.
   - report-template.md:91 says "Pre-existing findings … never block".
   - code-passes.md:120 moves the added part to the main Findings.
   - The verdict depends on which file was read last; the template is read last, at step 10, so it does not block. Also, "a new place it copies the defect to" is a new anchor by step 8's rule, so it is a new finding, not part of the old one.
   - Fix: make question 1 say what code-passes:120 says (the added part is reported under Findings and blocks by its severity; the rest stays pre-existing), and change template:44 to match.

3. "Its evidence lies in the diff between the base and the work's commit" (SR/SKILL.md:217), with "In design mode, questions 1 and 2 apply only to a revision" (SR/SKILL.md:221) — C2. Code mode also reviews "a file or module" at one commit, where there is no base and no diff.
   - Read literally, every finding then fails question 2 and goes to "Outside the scope", so nothing ever blocks in a module review.
   - Only design mode is exempted, so the reader cannot assume the same exemption for code.
   - Fix: extend line 221 so that questions 1 and 2 do not apply to a review with no change.

4. "Before the verdict, test every finding that would block" (SR/SKILL.md:213) — C1/C2. The four questions have no place among the method steps, and "before the verdict" means step 10, which comes after step 9 has written the ledger.
   - So the ledger records the finding as confirmed and not pre-existing (code-passes:119). Then questions 1, 3 and 4 move it to Pre-existing, Unresolved or Raised and refuted.
   - Line 179 says to print the finding blocks from the ledger, which puts it back under Findings.
   - Fix: run the four questions after step 7 and before step 8, and list that in the method.

5. "Prefer the existing convention over a locally better choice." (EC:76; also EC:81 on published surfaces) against "Do not use role nouns that describe no operation: manager, handler, …" (DM:60), the suffix test (DM:99–101) and the pattern-name rule (DM:56–59) — C1.
   - Example: a codebase names every service class `XManager` or `XRepository` (with no swappable store), and a session adds a new one. EC requires `PaymentManager`; DM forbids it.
   - In review, each rule turns the other's choice into a finding (EC:91; DM Review).
   - The same clash exists inside WW: the Consistency entry (red-flags.md:84) against Vague Name (red-flags.md:62–64), for a `processX`/`handleX` convention.
   - Fix: one line in EC "When consistency gives way" saying which rule governs the name of a new module.

6. "a request or an acceptance in an earlier round" … "under "Raised and refuted" with the earlier position as the refuting evidence when it does not" (SR/SKILL.md:219) — C1/C2.
   - "Acceptance" is undefined: an earlier approval of unchanged code reads as one. Question 4 then turns a defect that step 7 confirmed with evidence into "refuted", with an opinion as the refuting evidence.
   - That contradicts step 7 ("Rejected: with the refuting evidence quoted and located"), code-review.md:20–21 (prose is not corroboration), and line 214 ("still reported" against "not raised").
   - With a ledger, ledger.md:24 then records it as rejected, which "stops the next review from raising" a real defect.
   - Fix: define "acceptance" as an explicit statement on that point (a non-risk, an accepted trade-off, an answered question), and file a confirmed finding that fails question 4 as non-blocking, never under "Raised and refuted".

7. "A departure from the codebase's established name or mechanism for a concern is a finding." (EC:91) against "follow the one used by the nearest code of the same layer" (EC:63) — C1/C5.
   - Example: 30 uses of `getX` across the codebase, 4 uses of `xOf` in module M. A change in M that correctly follows EC:63 is flagged by EC:91, which counts across the whole codebase.
   - Nothing separates an "established" form from a split, so EC:96 ("split … not the change's fault") may apply instead, or may not.
   - Fix: in review, compare against the nearest code of the same layer; a codebase with two forms is a split (EC:96), not a departure.

8. "Same as a fixed finding: when the candidate is confirmed, it is a regression. Report it under Findings" (SR/references/ledger.md:17) — C1.
   - Example: fixed finding F-0012 has regressed on the base branch through another merged change. ledger.md says to report it under Findings, so it blocks if high. Question 1 says it occurs at the base, so it is pre-existing and does not block.
   - Fix: add "when it occurs at the base too, it goes under Pre-existing findings ("What may block", question 1)".

9. "There is no change and no base: "pre-existing" findings and the step 1 test comparison do not apply." (SR/references/design-passes.md:21) — C1/C3.
   - SKILL.md:221 now applies question 1 to a revision of a design reviewed before. A high finding in a section the revision left unchanged goes to "Pre-existing findings", but design-passes says that does not apply, and template:44 restricts the section to "code review of a change only".
   - Fix: add an exception for a design revision in design-passes:21 and template:44.

10. "or the codebase's convention is itself the problem, state the trade-off and choose" (EC:15) — C2/C5.
    - This has no limit. A session that finds the layer's error-value convention worse than exceptions can call it "the problem" and introduce exceptions in new code.
    - EC:76 forbids that, and EC:79 allows a departure only for a bug, a security problem or a broken contract.
    - Fix: replace the clause with "or following the convention would cause a defect (see "When consistency gives way")".

11. "One other place is not a convention." (EC:93) with "Choose the platform's or the framework's idiom." (EC:70) — C1/C5.
    - Example: one `orderOf` exists. Read with EC:93's definition, there is "no convention yet", so the session writes `getUser`. That is the very pair EC:43 calls wrong, and it contradicts "Use what you find" (EC:34).
    - Fix: limit EC:93 to review findings; when writing, follow even a single existing use of the same kind.

12. "When a review stops before step 2, and in Readiness, check it on its own first" (SR/SKILL.md:55) — C2.
    - Whether a review stops at step 1 (a failing project command, a design that is not reviewable yet) is known only after step 1 has run, so "first" cannot be honoured. The session reports "not ready" with the suspicion untested.
    - More broadly, the suspicion is checked only after all entry commands and a read of every line in scope (line 101). That is hard to square with the user's "check it first". WORKBENCH records the step-2 placement as a deliberate fix, so the author should decide.
    - Fix: "check it before reporting the stop", or check it at step 1, right after recording it.

13. "When the same tests or rules fail at the base with the same messages" (SR/references/readiness.md:19) — C2.
    - Readiness never says what "the base" is for uncommitted work. If the session committed earlier, HEAD already contains its own breakage, which then shows as "pre-existing; it does not block", and the session commits and pushes.
    - The same line also says to fix "when the failure is in this session's change" before saying how to tell.
    - Fix: define the base as the commit this session's work started from, and put the base comparison before the fix rule.

14. "in code, list it under "Unresolved" with the choice the author has to make" (SR/SKILL.md:218) — C1.
    - A trade-off was confirmed at step 7, but template:48 defines Unresolved as "neither confirmed nor refuted", and ledger.md:24 records unresolved items as open. The report therefore misstates its verification state, and the ledger may hold it as open.
    - Fix: mark it in Unresolved as "confirmed trade-off, not blocking", and record it as confirmed.

15. "become one finding or a question" (SR/SKILL.md:219) — C3. In code mode there is no "Questions for the author" section; it exists only in design mode (template:71–76). The session has nowhere to put the question.
    - Fix: "or, in code, a trade-off under Unresolved; in a design, a question for the author".

16. "follow the convention the codebase already has ("when in Rome")" (WW/references/red-flags.md:84; also WW/SKILL.md:73, "breaks the codebase's own consistency") — C2.
    - A WWJOD review of a pasted snippet does not load EC, because no file matching its glob is in play, so EC:92's search-and-count requirement is absent.
    - The session then names a "convention" from the snippet and recommends renames that may go against the real codebase.
    - Fix: add "establish the convention by a search with counts; from a snippet alone, report the inconsistency without naming a convention".

17. "A name already used for one thing is not reused for another." (EC:44, with "variables" in EC:8) — C2/C5.
    - It has no scope limit, so it fires on local variables in unrelated functions (`result`, `user`, `config`). Sessions invent odd local names, or reviewers flag reused locals as "one name for two concepts".
    - Fix: limit it to names visible beyond one function (exported symbols, types, domain terms).

18. "Read when the mode table sends work there." (SR/SKILL.md:250) — C3.
    - Lines 66–67 also send work to Readiness: all of the work written in an earlier session, and "Readiness steps 1, 2, 4 and 5" for the reviewer's own part. Those steps exist only in readiness.md, but neither line says to open it.
    - readiness.md:3 and :5 cover only work from "this session" (plus the partial case).
    - Fix: change the trigger to "when Modes sends work there (the table or the authorship rules under it)", and add "or an earlier one" at readiness.md:5.

19. "The book applies it to names, coding style, interfaces, design patterns and invariants" (WW/references/red-flags.md:82) against "Ignore formatting and idiom preferences unless they cause obscurity." (WW/SKILL.md:39) — C1.
    - Step 2 sweeps every catalog entry. Mixed formatting or idioms count as "coding style" inconsistency under Consistency, but step 1 and the scope rule ("Do not … restyle code") exclude them.
    - Fix: add to "Not this flag" that formatting and style choices left to a formatter are out.

20. "it does not count as raised by this round in step 5" (SR/SKILL.md:229) — C3. Everywhere else, a bare "step 5" means method step 5, the targeted pass (ledger.md is headed "Step 5: targeted pass"). Here it means Follow-up step 5, the count of findings raised against findings closed. Misread, a miss counts towards "raises more than it closes" and stops the follow-up rounds early.
    - Fix: write "in the count of Follow-up step 5".

Category summary:
- **C3, pointers into and out of ledger.md and readiness.md:** all section names, step numbers and file paths resolve. The only gaps are 18 (when to open readiness.md) and 20.
- **C4:** no standalone false claim. The template/code-passes mismatch in finding 2 is the closest.
- **C5:** EC:66 and EC:80 hold the line against unasked renames and restructuring, and I found nothing in the new rule that breaks it. The problems are how a "convention" is established (7, 11) and the unlimited override (10). Finding 5 (the conflict with decorative-modules) is listed under C1.
