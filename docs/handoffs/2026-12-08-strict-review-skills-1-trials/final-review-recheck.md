# Re-check of the final-review fixes (2026-12-08)

`skill-final-review` fronts 1 and 2 only, on the changes since `07c5116`, in a fresh agent. The author chose to apply all 19 findings and the brief-limit wording noted at the end.

---

FINAL REVIEW: strict-review + findings-ledger. I checked only fronts 1 and 2, and only the changes since 07c5116.
Verdict: fix first. 19 blocking findings, 0 non-blocking (fronts 1 and 2 are both blocking fronts). They are ordered by impact; B17–B19 matter least.
Size: not measured, because front 6 was skipped.
Paths are relative to /home/user/agent-skills/skills/development/ (SR = strict-review/, FL = findings-ledger/). I edited no files.

BLOCKING

B1 conflict — "Ask before anything that would change the working tree or write outside it, such as a database or a remote service." (FL/SKILL.md:48) — The same paragraph requires every reproduction to run in `git worktree add --detach` or a scratch copy, and both of those write outside the working tree. Ledger writes made in place (README.md:68) change the working tree, and writes made from a branch go to a worktree outside it. Miss step 4 ("Write it without asking", :127) and Learn step 3 ("may be written without asking", :144) now contradict this line. A session will either ask before every reproduction and every raise/set/note, or decide the sentence can't mean what it says and drop it, including for the database case it was written for. — Fix: scope it: "During a reproduction, ask before anything that writes to a database, a remote service or other shared state; the worktree, the scratch copy and ledger writes need no yes."

B2 conflict — "A project block with the same key wins." (FL/assets/README.md:221) — `learn`, `counters` and the miss path read only the project's checks.md.
- **Confirmed store class:** take a class that is carried in through `Store:` as `active` and then confirmed in this project. `learn` sees "no check" and proposes a candidate (ledger.py:1008), and Learn step 3 writes it without asking. From then on `brief` skips the store block, because the key exists in the project, and also skips the project block, because it is only a candidate. The class drops out of every brief without notice.
- **Missed store class:** a miss of a class that exists only in the store makes the tool append a TODO skeleton and print "added" with no earlier status (ledger.py:410-423). Miss step 4 then has the session write a fresh rule for a check that already failed, which is the rewording learning.md:72-73 forbids.

Fix: a project block wins only when its status is active, mandatory, mechanized, retired or rejected. Also, either have learn, counters and the miss path read the store, or require copying the store block before a project block with the same key is written.

B3 conflict — "When it wrote part of the work, review the rest, run Readiness on its own part" (SR/SKILL.md:64) plus "Here the author checks its own work, so it may edit" (:220) — Example: the session reviews branch X, and it wrote commit A on that branch itself.
- **Rules that forbid edits:** Code mode forbids edits to the work under review (:49). "The only write to the repository is the ledger entry at step 9" (:52) has no mode scope, so it forbids Readiness edits too.
- **Rules that require edits:** Readiness step 3 removes what the task did not need, and step 6 fixes failing checks.
- **Effect of editing:** edits made mid-review move the work away from the reference commit recorded at step 1, so quotes and line numbers stop matching. Readiness also assumes the work is not yet committed ("These go into the commit or review description", :230), but A is already committed.
- **Second conflict:** when the reviewer checks its own fixes, :63 ("the only honest mode is Readiness") and :65 ("runs the Follow-up steps") both fire, and nothing says which one wins.

Fix:
- On its own part of work under review, Readiness runs without edits (steps 1, 2, 4 and 5), and changes wait until the report is delivered.
- Scope :52 to Code, Design and Follow-up mode.
- Open :65 with "As the one exception to the line above,".

B4 conflict — "Match every candidate that step 7 confirmed or left unresolved against the findings from the brief." (SR/SKILL.md:163) — Step 9 says "Record rejected candidates too" (:179).
- **Refuted candidate:** suppose a pass raises a mechanism the ledger already holds as rejected or open, and step 7 refutes it. Step 8 never compares it with the ledger, so step 9 raises a second finding for the same mechanism at the same anchor, which breaks README rule 2. If the ledger entry was open, it stays open even though the review just refuted it.
- **Unresolved match on a fixed finding:** an unresolved candidate that matches a fixed finding gets a note (:169). It also becomes a new open finding, because :179 says "Record unresolved candidates as open".
- **Severity:** the tool requires `severity` on every raise, but the Severity section defines it only for confirmed and unresolved candidates.

Fix: match every candidate at step 8, including rejected ones. A matched candidate is recorded on the existing finding (a note, a raised-again note or a state change) and is never raised again. A rejected candidate gets the severity it would have had if confirmed.

B5 conflict (standing preference) — "Then check the suspicion recorded at step 1, if any, as its own item and before any pass" (SR/SKILL.md:98) — This rule exists only in steps 1–2 of a review. Example: the user says "I think the retry double-charges", and the entry checks fail on the work but not on the base. Step 1 stops with "not ready for review" (:82), and the suspicion is never checked or mentioned. The same happens in these cases:
- the scope is too large and the review proposes a split (:88);
- a design is "not reviewable yet" (design-passes.md:174);
- the reviewer wrote all of the work, because Readiness has no suspicion step and its own rule puts a failed check in the first line (:231).

Even when nothing stops the review, the suspicion is checked only after the entry checks and a full read of the scope. This breaks the preference to check a named cause first and start with the result. — Fix: move the rule above Modes: "In every mode, a suspicion the user names is checked first, and the first line of every report (a stop and a Readiness report included) gives its state: confirmed, ruled out (evidence) or untested (reason)."

B6 conflict — "The verdict opens with this state. A confirmed suspicion is a candidate like any other from here on." (SR/SKILL.md:98; report-template.md:23) — "This state" is the result from step 2, but steps 4–7 can change it. Two examples:
- Step 2 cannot test a suspected race, so it records "untested". The State-and-time pass then finds the race, and step 7 confirms it as F-0014. The verdict opens "untested" above F-0014.
- Step 2 records "confirmed", and step 7 refutes it. The verdict says "confirmed (identifier)" for a candidate that is listed under "Raised and refuted".

"Confirmed" names two different states, one at step 2 and one at step 7. — Fix: "The verdict opens with the suspicion's state after step 7: confirmed (identifier), ruled out (refuting evidence), unresolved (what would settle it) or untested (why)." Mark the step 2 result as provisional.

B7 conflict — "Save the brief to a file without reading it, and open it only after your own passes over the work" (FL/assets/README.md:70) — Line 4 of the same file still says "Every review of this project reads it before it starts". A reviewer other than strict-review meets line 4 first and reads the ledger before its own passes. It is then steered by the expected findings, which is exactly what line 70 was added to prevent. — Fix line 4: "Every review runs its brief before it starts, opens it only after its own passes, and writes to the ledger when it ends."

B8 conflict — "Ask whether the check stays `mandatory`, and change the status only on their answer." (FL/SKILL.md:130) — Suppose the user answers "keep it retired" and the session sets the status back. Every later `learn` proposes "set Status to mandatory" for the same miss again. That proposal fires whenever missed > 0 and the status is neither mandatory nor mechanized (ledger.py:1002), and learning.md:57 says it repeats "only when that did not happen". The user's decision comes back at every learning step, which goes against "Keep the rejected … so that later sessions do not propose it again" (:161). — Fix: `learn` skips the proposal when the check's status changed after the miss (a later Status note), and learning.md:57 says so.

B9 conflict — "Reading the fix for new defects is a review: offer one instead of doing it here." (FL/SKILL.md:117) — This task's run has "scope is the fix" (:114). `covering_runs` counts every ended run whose scope holds the place, of any kind (ledger.py:300-338). So when a defect introduced by the fix comes to light later, the tool names this Follow-up run as one that could have seen it and sets the class's check to mandatory. That blames a run that was told not to look. — Fix: `covering_runs` skips follow-up runs that recorded no passes, and the README says so.

B10 conflict — "or to `absent` when it cannot be reproduced" (FL/SKILL.md:115) — The same step says to reproduce "when that is possible", so "cannot be reproduced" covers two cases: the reproduction ran and the defect did not appear, or there was no way to run it. In the second case README rule 4 says a finding a run did not look at keeps its state, but this line sends it to `absent`. `brief`, `report` and `stale` never list absent findings (ledger.py:931-933), so an unverified open finding disappears from every later review. If step 3 then records `fixed`, leaving `absent` requires `seen_in_run`, which a finding nobody saw cannot honestly supply. — Fix: "to absent when the reproduction ran on the state before the fix and the defect did not appear; when no reproduction can run, leave it open with settle_by."

B11 escape hatch — "`ledger.py check` reports an identifier used twice; renumbering the later one is the one hand edit of these files" (FL/assets/README.md:65) — Nothing runs `check` after the user commits a second review's ledger changes. findings-ledger runs it only after a hand edit of checks.md (SKILL.md:152), and strict-review never runs it. Meanwhile every other command handles the duplicate without warning: `fold_findings` keeps the later raise and applies every state event that follows it in the file, whichever review wrote it, so the next brief shows a wrong state. Even when `check` does run, "the later one" is undefined, and state and note events carry `run` only optionally, so a person cannot split them between the two findings. — Fix:
- `fold_runs` and `fold_findings` refuse a duplicate id, so every command stops with the message;
- "later" means the run whose start line comes later in runs.jsonl;
- state and note events written during a run must carry `run`.

B12 conflict (between the two skills) — "When the finding is `open` and the review verified it, also set it to `confirmed`" (FL/SKILL.md:82) against "Same as an open finding: report it once, under its existing identifier." (SR/SKILL.md:170) — This rule exists only in findings-ledger, not in the README that strict-review writes through. Suppose strict-review confirms F-0003 while the ledger holds it as open. No rule moves it to confirmed, so:
- step 10 prints its block from the ledger under Findings, and the block reads "Verified: not yet; unresolved" (ledger.py:847-849);
- two runs later, `stale` lists it as unverified.

The ledger's state then depends on which skill wrote it. FL:84 has the same gap: a verified finding reopened from rejected stays open. — Fix: put the rule in the README and in strict-review step 8, and at FL:84 add "then confirm it as in step 6 when the review verified it".

B13 escape hatch — "Ask before running a check, or exercising behavior, that writes outside the working tree" (SR/SKILL.md:51) — The skill itself prescribes runs that write outside the working tree: "run a scratch copy" (:50) and "a short script in a scratch directory" (code-passes.md:113). Most test runners also write to temp and cache directories. Whether a test suite writes to a database is usually unknown until it runs. So the session either asks before every run, or treats the rule as not meant literally and runs integration tests against a shared database without asking. That second case is exactly the user's "ask before any destructive check" situation. — Fix: "Before running a check, read its configuration; ask when it names a database, a service URL, a registry or credentials, or when you cannot tell. Writes to the scratch copy, temp directories and caches do not count."

B14 conflict (between the two skills) — "This skill's Follow-up task is for checking a fix when no review is running." (FL/SKILL.md:45) — Suppose a strict-review report has already been delivered, and the user says "I fixed F-0003, check it". No review is running, so findings-ledger takes the request: it reproduces, records, and offers a review. strict-review's Follow-up mode fires too ("Fixes exist for earlier findings", SR/SKILL.md:60, and "re-review after fixes" in its description), and that mode reads each fix for new defects. The "no review is running" condition doesn't separate the two skills, and they differ on whether the fix gets read. — Fix: decide by the request: "When the user asks for a re-review, or a review in this conversation raised the finding, the review method's follow-up runs; this task verifies a recorded finding's fix on its own."

B15 escape hatch — "When it fails there with the same output, record it in the basis as a pre-existing failure and go on." (SR/SKILL.md:82; also :231) — Test output carries durations, temp paths and line numbers that shift with the change, so "the same output" almost never holds literally. The session will either stop on every pre-existing failure, or call any similar output "the same". Neither line says how to reach the base without touching the working tree, and for uncommitted work in Readiness the reflex is `git stash` or a checkout. — Fix: "the same checks fail at the base on the same tests or rules with the same messages; run them in a separate worktree of the base."

B16 escape hatch — "fix it and rerun from step 1, or report the failure and ask" (SR/SKILL.md:231) — Nothing says when to choose which, and nothing limits the fix-and-rerun loop, so a flaky test or environment failure can repeat it indefinitely. Follow-up mode, by contrast, stops after three rounds (:243). — Fix: "When the failure is in this session's change, fix it and rerun from step 1, at most twice; otherwise, or after that, report and ask."

B17 conflict — "A test-quality skill's verdicts enter the Tests as evidence pass as candidates." (SR/SKILL.md:48) — Three problems:
- **No pass to enter:** on a small scope, Tests as evidence often doesn't run, because it takes a place only when a test was removed, skipped or weakened (code-passes.md:21-23).
- **Steers the pass:** step 4 keeps the brief and other passes' results out of each pass (:114, :117), so handing a pass another skill's verdicts is the same kind of steering input.
- **Undefined term:** "test-quality skill" is never defined.

Fix: "Verdicts from a skill that judges whether tests can fail are added to the candidate list after step 4, marked with their source, whether or not Tests as evidence ran, and go through steps 6 and 7."

B18 escape hatch — "`present` when the author supplied the output of the project's own test, lint and build commands; `absent` when the author supplied none" (FL/assets/README.md:171) — An author who pastes only test output fits neither value. The pair also names this one thing two ways: strict-review calls these commands "the project's checks" (SR/SKILL.md:78, :81). Meanwhile "check" in both skills also means a checks.md block (README.md:38; SR step 5), which breaks one term per thing. — Fix: use one name in both files, for example "the project's own commands: tests, lint, build". Add: "present when the output covers every such command the project names; otherwise absent, naming what was supplied".

B19 conflict — "Only the class carries over to later reviews and to other projects." (FL/SKILL.md:32) — Findings do carry over to later reviews: that is the README's stated purpose (README.md:5) and what `brief` prints. Read literally, this line says that a later review of the same project inherits only classes. The intended meaning is the one stated at learning.md:128. — Fix: "Only the class carries over to other projects; findings stay in this one."

CLEAN: none. Both fronts have findings.

Outside fronts 1–2 (noticed in passing, not assessed): FL/SKILL.md:162 says "active ones up to a limit (12 by default)", but the tool counts mandatory checks inside those 12 (ledger.py:902).
