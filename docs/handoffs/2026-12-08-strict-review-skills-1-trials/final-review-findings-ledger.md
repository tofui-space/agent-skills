# Final review of findings-ledger (2026-12-08)

Run with `skill-final-review` in a fresh agent that read the files from disk, after the second trials. The reviewing session spot-checked the strongest claims against the files and the tool; all held.

Which findings were applied is recorded in `WORKBENCH.md`.

---

FINAL REVIEW — findings-ledger
Verdict: fix first — 11 blocking, 12 non-blocking
Size: body 2832w · description 148w (834 chars) · corpus median 1554w, max 5977w (wc -w of the 62 installed SKILL.md files)

How I checked: I read SKILL.md, assets/README.md, references/learning.md and references/sources.md in full from disk. I read all of scripts/ledger.py, but only to check that it agrees with the text, not as a code review. I read strict-review/SKILL.md in full because it is the one skill in the catalog that overlaps this one. I read the names and descriptions of all 62 installed skills and of the author's catalog. I tested the tool's behaviour on a copy in a throwaway git repo at <scratch>/final-review-ledger/repo. Nothing under /home/user/agent-skills was changed.

BLOCKING

1. conflict — "Do NOT use it to carry out a review" (SKILL.md:3), against "| Follow-up | A fix exists for a finding |" (SKILL.md:72) and "when a follow-up raises more findings than it closes" (SKILL.md:116).
   - What goes wrong: the Follow-up task is itself a review run. It reads the fix for new defects and raises findings. It also repeats strict-review's Follow-up mode (strict-review/SKILL.md:229-237), which fires on "to re-review after fixes". The Precedence section (SKILL.md:47-50) covers the user and the README but says nothing about other skills.
   - Fix: add one precedence line: when a review method is running, that method does the follow-up and records it through the README; this skill's Follow-up applies only when the user asks to verify a fix without a review. Narrow the anti-trigger to match. The line can say "another review method", so the decision that strict-review stays standalone holds.
   - Situation: the user says "I fixed F-0004, re-review it", and both skills fire. The session either records two follow-up runs for one re-review (each procedure starts its own run), or uses this skill's lighter follow-up in place of the review method's, which has no separate passes and no refutation. Neither file says which skill governs.

2. conflict (README read by other sessions) — "Every review of this project reads it before it starts" (assets/README.md:4) and "Before a review: the checks to run, the findings already recorded in scope, the files with history." (assets/README.md:237), against "Until the review's targeted pass, leave the ledger directory out of every search of the repository" (assets/README.md:69).
   - What goes wrong: "targeted pass" is never defined in the README. The guard against being steered by the brief, "A reviewer's first passes should be made without the brief, so that they are not steered by it." (references/learning.md:151), is only in a file that is not copied into the project.
   - Fix: next to the `brief` command, say in plain terms: run `brief` before the review, save its output without reading it, and open it only after your own passes. Replace "targeted pass" with "the pass that uses the brief".
   - Situation: a session using any review method other than strict-review finds review-ledger/README.md. It runs `brief` as the Commands section says, reads the output, and then reviews where the output points. That is the steering the skill's own risk table warns about. The condition on line 69 never arrives, because that method has no "targeted pass".

3. conflict — "If it does not exist, ask once where it should live. Offer `docs/review-ledger/` as the default." (SKILL.md:55), together with "An explicit instruction from the user about where the ledger lives ... overrides the defaults here." (SKILL.md:47).
   - What goes wrong: sessions find the ledger only by its directory name: "Search the project for `**/review-ledger/findings.jsonl`" (SKILL.md:54; strict-review/SKILL.md:98 uses the same glob).
   - Fix: at step 2, say the user chooses the parent directory, and the directory itself must be named `review-ledger` because every reader finds it by that name. Add this exception to Precedence.
   - Situation: the user answers "put it in .quality/". The session creates `.quality/` with the ledger files. The next session's search finds nothing, so it asks again and creates a second ledger, and strict-review reports that it "started without history".

4. conflict — "A check that was already `mandatory` is left unchanged." (SKILL.md:124) and Miss step 4, whose branches (SKILL.md:126-129) cover only: a skeleton, a `candidate` or `active` block, a `mandatory` block, and a miss outside scope. Against "Keep the rejected. A check the user rejected stays in `checks.md` with status `rejected`" (SKILL.md:158) and "Change nothing else in a block the user confirmed without asking." (SKILL.md:130).
   - What goes wrong: on a miss in a covered place, the tool changes a `rejected` or `mechanized` check to `mandatory`. My scratch run printed "check 'k-rej' changed: Status is now mandatory (was rejected)", and the same happened for `mechanized`. `retired` goes through the same code path: set_check_status (ledger.py:386-414) skips only a check that is already mandatory. Step 4 has no branch for these statuses.
   - Fix: add a branch to step 4. When the tool prints "(was rejected / retired / mechanized)", tell the user that an outcome overrode their earlier decision, or that the mechanical gate let the class through, and ask whether to keep `mandatory`. Write that exception into "Keep the rejected".
   - Situation: the user had rejected a check as noise, and a covered miss is then recorded for that class. The tool makes it mandatory without saying more, and the block's other lines (including "Confirmed by the user") stay as they were. Finding no branch for this, the session either says nothing or sets it back to `rejected` to follow SKILL.md:158, which undoes the one automatic promotion the skill allows.

5. conflict — "and is the verifier (`independent: true`: it did not raise the report)" (SKILL.md:122), against "`independent`: `true` when the verifier is not the pass or person that raised the finding, and did not see its reasoning." (assets/README.md:91).
   - What goes wrong: the two give different values when this session found the defect itself, and when the session read the reporter's explanation of the mechanism.
   - Fix: make them agree. For example: `independent: true` only when the report came from someone else and this session checked the evidence itself; `false` when this session found the defect.
   - Situation: a test this session ran exposes a defect in code that an earlier run covered, and the user says "record that as a miss". By the README the value is `false`; the Miss step makes the session write `true`, and `block` prints that verification as "independent".

6. missing exception — "It may run project code to reproduce a miss, when the working tree is left as it was (no changed file, no new file such as a bytecode cache)." (SKILL.md:50).
   - What goes wrong: the working-tree condition covers only a miss. Two other steps run code at another commit with no condition and no stated method: "reproduce the original evidence on the state before the fix when that is possible" (SKILL.md:114) and "Otherwise check it now, at the run's commit and with any reproduction the review gives" (SKILL.md:85).
   - Fix: make the Precedence line general. Every reproduction (Miss, Follow-up, Record step 3) runs in a separate worktree (`git worktree add --detach`) or a scratch copy and leaves the working tree as it was. Anything that would change the working tree needs the user's yes first.
   - Situation: the user has an uncommitted fix and says "check my fix for F-0003". To get "the state before the fix", the session stashes the fix or checks out the old file in the user's own working tree, then runs the tests there. That can write a bytecode cache, and the fix is at risk if the stash does not restore cleanly. Your standing rule is to ask before any destructive check, and nothing in the skill makes the session ask.

7. escape hatch — "| Status and upkeep | The user asks what is open, or the ledger has not been checked for a while |" (SKILL.md:75).
   - What goes wrong: a session cannot evaluate "for a while", because nothing records when `stale` last ran. No other task runs `stale`. So the promise "When the premise no longer holds, the dismissal lapses and the finding is reopened." (assets/README.md:117) depends on the user asking.
   - Fix: name the condition, for example "run `ledger.py stale` at the end of every task that wrote to the ledger, and report its lines".
   - Not a finding: "Several runs exist" (SKILL.md:74), because references/learning.md:19 gives the number ("three or more ended runs since the last time").
   - Situation: a dismissal with `recheck_when: 2027-01-31` passes that date in code that no review touches. Record, Miss and Learn never run `stale`, so the finding stays dismissed until the user happens to ask what is open.

8. missing exception — "Same as a finding in `open`, `confirmed`, `partly-fixed` or `regressed`: do not raise it again. Record a note on that finding with the run" (SKILL.md:84).
   - What goes wrong: Record handles what a review says about earlier findings only when it matches an incoming finding, and then only with a note. Step 6 (carry over the review's verification) applies only to new findings. Nothing applies the README rule "A finding that a run looked for and did not see becomes `absent`." (assets/README.md:47).
   - Fix: in step 3, when the review verified a matched `open` finding, set it to `confirmed` with the review's verification, as in step 6. Add a step: an earlier finding that the review looked for and did not see goes to `absent` with `last_seen_run`.
   - Situation: an imported review says "F-0002 still present; reproduced: <output>" and "F-0005 looked for, no longer present". The session adds two notes and nothing else. F-0002 stays `open`, and `stale` later lists it as "still unverified after 2 later runs". F-0005 stays in `report` as work to do.

9. staleness, already false — "When the change is abandoned, set each of its findings that is still open, confirmed or regressed to `absent`" (assets/README.md:74).
   - What goes wrong: the tool refuses `regressed` → `absent` (ledger.py:56). My scratch run printed "error: a finding in state 'regressed' cannot move to 'absent'; allowed: fixed, partly-fixed, dismissed". Line 74 also contradicts the README's own table of allowed changes (assets/README.md:109).
   - Fix: either add `absent` as an allowed change from `regressed` (in the tool and the README table together), or state the path for a regression seen only in an abandoned change: back to `fixed`, with `fix_ref` "change abandoned" and the review's run.
   - Situation: a branch review moved F-0002 from `fixed` to `regressed`, and then the branch is dropped. The session follows line 74 and the tool refuses. The only allowed targets need either a fix reference and a verifying run for a fix that never happened, or a person's dismissal. So the base record keeps a regression the base branch never had, and `report` lists it as work.

10. staleness, already false — "two branches reviewed at the same time must not hand out the same identifiers. So when the work under review is a branch or uncommitted changes, both reading and writing happen in a separate worktree of the base branch" (assets/README.md:55-56). The same claim appears in references/sources.md:39: "concurrent branches do not hand out the same identifiers".
   - What goes wrong: each review's worktree starts from the committed base, and `next_id` counts only the files in that worktree (ledger.py:200-202). In my scratch run, two worktrees of one base both gave out R-0001 and F-0001.
   - Fix: state the real condition. The record must be committed to the base branch before the next review creates its worktree; until then, the next review neither sees the earlier findings nor gets distinct identifiers. Either drop the claim about identifiers or add a guard in the tool.
   - This does not reopen the worktree decision recorded in WORKBENCH; only the stated guarantee is false.
   - Situation: two sessions review two branches on the same day, and the user has not yet committed either record (the README says "Leave the changes there uncommitted", assets/README.md:64). Both write F-0001 onwards. When the user commits both to the base branch, `fold_findings` keys findings by id (ledger.py:185). The second `raise` of F-0001 replaces the first, and the state changes of both findings land on one entry. The second review also never saw the first review's findings.

11. staleness, already false — "a review reads it with `ledger.py brief --store <file>`" (references/learning.md:131), together with "With what status: `candidate` until the class is confirmed in a second project" (references/learning.md:134).
   - What goes wrong: no reviewer is told to pass `--store`. The README's brief command is `brief --paths <path>...` (assets/README.md:240), strict-review runs "the brief command it documents" (strict-review/SKILL.md:102), and the store's path is recorded nowhere a project session can find. Even with `--store`, `brief` skips every block that is not `active` or `mandatory` (ledger.py:864), so a class carried at the prescribed `candidate` status never reaches a review.
   - Fix: record the store's path in the project (for example a line in checks.md or the README), and add `--store` to the README's brief command. Then either list store candidates in the brief under their own heading, or carry a class at `active` once the user says yes.
   - Situation: the user asks to carry class `k` to other projects. The session writes a `candidate` block to the store and tells the user that later reviews will read it. No review ever shows it, so "confirmed in a second project" can never happen through the store.

NON-BLOCKING

1. staleness — three shorthands the tool does not accept as written:
   - "`then: confirmed` with `independent: true`" (SKILL.md:92): written as `"then": "confirmed"`, it makes `raise` crash with a Python traceback (`AttributeError: 'str' object has no attribute 'get'`, ledger.py:644) instead of an error message.
   - "reopen it with `set <F-id> open`" (SKILL.md:86): `set` also requires `--json` and, depending on the closed state, `new_evidence`, `premise_change` or `why`.
   - "Ask for whatever is missing among the reason, the justification, the premise the decision rests on, and when to recheck." (SKILL.md:104): a dismissal also requires `by`.
   - Cost: one failed call each.
   - Fix: write `"then": {"to": "confirmed", ...}`, name the fields needed to leave each closed state, and add `by`. In ledger.py, reject a `then` that is not an object.

2. staleness — "Record `fixed`, `partly-fixed` with what remains, or leave the state and say what failed." (SKILL.md:115).
   - Cost: the tool refuses `open` → `fixed` (scratch run: "a finding in state 'open' cannot move to 'fixed'"). The error lists the allowed states, so the session notices.
   - Fix: say that an `open` finding first goes to `confirmed` from the pre-fix reproduction, or to `absent` when it cannot be reproduced.

3. staleness — two small mismatches:
   - "A review loads only the checks whose scope matches, up to a limit (12 by default)." (SKILL.md:159): `brief` lists every `mandatory` check even past the limit (ledger.py:879).
   - "the order of durable forms from a test down to a check" (SKILL.md:166): the list actually starts at a type (references/learning.md:87).
   - Fix: "up to a limit for active checks; mandatory checks are always listed", and "from a type down to a check".

4. wording (your preference for one term per thing) — two terms are used for more than one thing:
   - "The record is a directory named `review-ledger/`" (SKILL.md:28), "Find or set up the ledger" (SKILL.md:52), "the project's record of review findings" (assets/README.md:3): "record" and "ledger" name the same directory throughout.
   - "Check" is defined as a block in checks.md (SKILL.md:36), but also means the project's own test and lint runs ("the output of the project's checks", assets/README.md:169) and the `ledger.py check` command.
   - Fix: use "ledger" only. Call the project's own ones "the project's test and lint commands".

5. noise — the body repeats the README, which SKILL.md:164 makes required reading, so each passage is read twice per session:
   - Terms: SKILL.md:34-39 ≈ assets/README.md:35-40.
   - Mandatory check results: SKILL.md:95 ≈ assets/README.md:173.
   - How a miss is recorded: SKILL.md:124 ≈ assets/README.md:278-279.
   - Keeping rejected checks: SKILL.md:158 ≈ assets/README.md:227.
   - The current code outranks the ledger: SKILL.md:160 ≈ assets/README.md:49.
   - The copies have already drifted: SKILL.md defines "Outcome", the README defines "Anchor".
   - Fix: keep the README's copy and point to its section from the body. Keep "Outcome" in the body.

6. token cost —
   - Body: 2832w against a median of 1554w. The three installed skills nearest in size (artifact-emulator 2986w, google-workspace 2973w, morning 2890w) are also multi-part workflow or tool skills, so the body alone is in range.
   - But "Read it before the first command in a session." (SKILL.md:164) adds the README's 3124w every time the skill fires: about 5956w, roughly the corpus maximum of 5977w. Learn and Miss add learning.md (2065w). Non-blocking 5's cuts are the way to bring this down.
   - Description: 148w against a median of 118w and a maximum of 173w; 11 of the 62 are longer. "so that a finding is settled once and each review makes the next one stricter" and "tracks each through fixed, dismissed, rejected or regressed" are explanation, not triggers. Cutting them saves about 25 words.

7. overlap — "Stop and return the decision to the user when the same finding stays open after three follow-up runs, or when a follow-up raises more findings than it closes." (SKILL.md:116) repeats strict-review/SKILL.md:237, and the pre-fix reproduction (SKILL.md:114) repeats strict-review/SKILL.md:234.
   - Cost: the skills ship together, so the copies will drift.
   - Fix: blocking 1's fix resolves this if this skill only records follow-ups.

8. leakage, overfit (nothing personal) — "Example: a `DayCount` type that cannot hold a negative number." (references/learning.md:87), "not "late_fee accepts negative days"" (references/learning.md:103), and the docstring "`src/loans/fees.py#late_fee`" (scripts/ledger.py:245).
   - These describe the seeded defect in the trial fixture (docs/handoffs/2026-12-08-strict-review-skills-1-trials/code-trial.md:23 and ledger-trial.md:155).
   - Cost: a re-run of the trials on that fixture is primed by these examples. WORKBENCH already discounted strict-review trial findings for this reason.
   - Fix: use an example from another domain.

9. guardrails (a question, not a proposal to remove them) —
   - "A rewrite in one pass loses the detail that makes an entry usable." (SKILL.md:155) is aimed at a model compacting the record.
   - "Do not reword it and try again: a second wording of the same instruction fails the same way." (references/learning.md:73) is aimed at a model rewording a check that failed.
   - Both cite sources (ACE, and Every's compound-engineering plugin). Whether current models still behave this way cannot be checked from the inside. The decision is yours; the cheap test is a trial run without the line.

10. description and body disagree — the description promises answers when the user "asks what was dismissed and why, or whether a finding was raised before" (SKILL.md:3).
   - Cost: neither the task table (SKILL.md:68-75) nor Status and upkeep (SKILL.md:147-149) names a command for those questions. `list --state dismissed`, `show <F-id>` and `list --path` are listed only in the README (assets/README.md:261-262).
   - Fix: add those commands to Status and upkeep.

11. repeated tool output — "Each line needs a decision; do not resolve them silently." (SKILL.md:148).
   - Cost: `stale` prints every dismissal whose `recheck_when` is an event ("check by hand") on every run. There is no way to record that it was rechecked, so the same lines come back every time.
   - Fix: let a note mark a recheck, or say these lines need a decision only once the event has happened.

12. wording — "Every `compound-engineering` plugin" (references/sources.md:23-24).
   - Cost: "Every" is the publisher's name, but it reads as "every plugin".
   - Fix: "the `compound-engineering` plugin by Every".

CLEAN: every front has at least one finding. Specifically:
- Front 4: nothing personal or secret. No person, employer or client names, usernames, home paths, internal URLs or credentials appear in any file. Only non-blocking 8's fixture examples were found.
- Front 1, your four standing preferences: no rule in the skill conflicts with them, except where blocking 6 touches "ask before any destructive check" and non-blocking 4 touches "one term per thing".
- Front 1, installed skills: none of the 62 installed skills records review findings, so there is no conflict there. The overlap is with strict-review in your own catalog (blocking 1 and 2, non-blocking 7).

Front 5 — checks that passed (text agrees with the tool):
- Subcommands: every one the text names exists in the parser: init, run-start, run-end, raise, set, note, list, show, block, brief, counters, learn, check-set, stale, report, check.
- Flags of run-start: --kind, --target, --commit, --scope, --out-of-scope, --follows, plus:
  - --independent yes|no|unknown
  - --contexts separate|one|unknown (default unknown)
  - --entry-evidence present|absent|failed|unknown
- Flags of list: --state, --class, --path.
- Flags of brief: --paths, --store, --limit (default 12).
- Flags of learn, with defaults: --dry-run, --mechanize-after 2, --narrow-after 2, --retire-after 3, --relax-after 5.
- Flags of check-set: --note.
- `--date` works both before and after the subcommand (I tested both).
- The README's state table and table of allowed changes match the tool's transition and required-field tables. Finding fields, note fields and run-end fields match the tool's lists.
- The proposal table in learning.md matches `cmd_learn`'s conditions and default thresholds. The counters columns match `cmd_counters`, which also prints a `status` column.
- The miss mechanics behave as described on a scratch copy: earlier covering runs are printed with their passes, a skeleton block is created when none exists, and an already-mandatory check is left unchanged.
- All named paths exist: scripts/ledger.py, assets/README.md, references/learning.md, references/sources.md. So do the cited README sections ("Where the ledger is read and written", "Fields of a run", rule 2) and learning.md's "since the last time" (line 19).
- The git commands named are valid: `git show <commit>:<path>`, `git rev-list -1 --before=<date> HEAD`, `git log -S`, `git worktree add --detach`, and `cmp`.
- The disagreements I found are listed above as blocking 9, 10 and 11 and non-blocking 1, 2 and 3.
