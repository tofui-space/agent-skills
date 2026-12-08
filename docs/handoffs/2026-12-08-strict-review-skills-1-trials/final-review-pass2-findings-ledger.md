# Second review pass: findings-ledger (2026-12-08)

Fresh agent, on everything changed since `426cb6f`, after the token cuts. Every finding was checked against the files and applied; the tool fixes were tested in a scratch repository.

---

Review of findings-ledger since 426cb6f, plus how strict-review uses the ledger. I edited nothing under /home/user/agent-skills; the repo's git status is clean. I ran every test in scratch repos under <scratch>/review-ledger-final/ (p2, p3, p4, proj) with `python3 -B`.

The listed behaviours mostly work: regressed→absent is accepted, every non-object `then` is refused, `check` lists duplicate ids, a follow-up run without passes is not counted as covering a miss, `brief` reads a `Store:` line, a project `candidate` does not hide a store block, and a miss copies the store block. The defects below are mostly in what these changes interact with. Most serious first.

1. "Same as an open finding: … At step 9, move it to `confirmed` or `rejected`" (strict-review/references/ledger.md:18, with :8 "Each finding still open in scope").
   - **Where it goes wrong:** `brief` puts every finding in ACTIVE_STATES under the heading "Still open: check whether each is still present" (ledger.py:47, :973). That includes `confirmed`, `partly-fixed` and `regressed`. A strict review that matches a candidate to a `confirmed` finding from that list does what step 8 says, and the tool refuses: `error: a finding in state 'confirmed' cannot move to 'confirmed'; allowed: fixed, partly-fixed, dismissed, duplicate, absent`. The same error comes back for `rejected`. `regressed` refuses both moves, and `partly-fixed` refuses `rejected`.
   - **Fix:** "Same as a finding in state `open`: move it to `confirmed` or `rejected`. Same as one in `confirmed`, `partly-fixed` or `regressed`: report it under its identifier and add a note at step 9." This matches FL SKILL.md:82.

2. "`learn` repeats it only for a miss no `Status note` names, so a status the user set after the miss stays" (learning.md:57; ledger.py:1043-1051).
   - **Where it goes wrong:** when a miss arrives while the check is already `mandatory`, `raise` prints "was already mandatory; its block is unchanged" and writes no Status note naming the miss (ledger.py:466-467, :773-774).
   - **Reproduced in p3:** `learn` proposed "return the check to active" after 5 clean runs. I applied it with `check-set null-deref active`. The next `learn` printed `- null-deref: set Status to mandatory. Evidence: missed in a covered place: F-0001.` It does this on every later `learn`, so the user's decision keeps coming back.
   - **Second path:** a session that applies a learn "set mandatory" proposal with a `--note` that does not name the miss reaches the same loop.
   - **Fix:** in the "unchanged" branch of `set_check_status`, still append `Status note: miss <id> while already mandatory`. Have the learn proposal say to put the miss id in `--note`.

3. "When the change is abandoned, set each of its findings that is still open, confirmed or regressed to `absent`" (README.md:77).
   - **Where it goes wrong:** a `regressed` finding here is a base-branch finding whose fix was verified. Only the abandoned change brought it back. Once it is `absent`, `brief` stops listing it, because `brief` shows only ACTIVE_STATES, CLOSED_STATES and `fixed` (ledger.py:968-970). The next change that reintroduces it is no longer under "Fixed: a reappearance is a regression".
   - **Consequence:** strict-review matches only "against the findings from the brief" (SKILL.md:161), so it raises a new finding at the same anchor. That breaks README rule 2, and the regression is never counted.
   - **Fix:** set a `regressed` finding of an abandoned change back to `fixed`, with its earlier `fix_ref` and `verified_in_run`. The tool already allows regressed→fixed.

4. "A defect in code the earlier round reviewed and the fixes did not touch is that round's miss" (strict-review/SKILL.md:229), against "**Miss**: a real defect that came to light outside a review" (README.md:40).
   - **Where it goes wrong:** strict-review's ledger.md step 9 never says how to record such a defect, which leaves two choices and both fail.
   - **Recorded with `"kind": "miss"`:** `raise` itself rewrites checks.md. It sets the check to mandatory, copies the store block, or adds a TODO skeleton. ledger.md:27 forbids that ("Do not write or change checks"). A skeleton stays `mandatory` with "Rule: TODO" in every later brief. `check` then reports "is mandatory but Rule is not written", and `run-end` will not end a run without a result for it.
   - **Recorded as an ordinary finding:** the earlier run is never counted as having missed it.
   - **Fix:** one line in ledger.md step 9. Record it as an ordinary finding of this run with a note naming the earlier run, and tell the user that recording the miss is findings-ledger's Miss task.

5. "Give `run` on every state change and note made during a review, so that those events can be told apart." (README.md:66)
   - **Where it goes wrong:** two reviews that start from the same base also get the same run id. In my test both worktrees printed `R-0004`, and both `set F-0002 confirmed` events carry `"run": "R-0004"`. So `run` cannot tell apart "the events that name it", and the renumbering cannot be done as described.
   - **Merge side effect:** the two `end` lines were byte-identical, and git's merge kept only one of them. After renumbering, one of the two runs has no end event.
   - **Fix:** say the later review's events are those below its own raise or run-start line (each review's events stay in one block after the merge), and drop the claim about `run`.

6. "`ledger.py counters` lists every class key in use, with or without a check" (SKILL.md:89; also README.md:129).
   - **Where it goes wrong:** keys that exist only in the store are left out. In p2, `brief` ran `unbounded-retry [active; from …/store/checks.md]`, but `counters` did not list it.
   - **Consequence:** a Record session finds no such key and creates a parallel one. The store's check then never gets counts, and a later miss of that class gets a TODO skeleton instead of the store block.
   - **Fix:** `cmd_counters` also lists keys from `named_stores()`, with their store status.

7. "When no reproduction can run, leave it `open` with `settle_by`" (SKILL.md:115).
   - **Where it goes wrong:** `settle_by` can only be set when a finding is raised. On an existing finding, `note` gives `error: a note has fields this ledger does not know: settle_by` and `set F-0005 open` gives `cannot move to 'open'`.
   - **Fix:** "record a note saying what would settle it", or add `settle_by` to NOTE_FIELDS.

8. "or to `absent` when the reproduction ran there and the defect did not appear", then step 3 "Record `fixed`, `partly-fixed`…" (SKILL.md:115-116).
   - **Where it goes wrong:** for a finding step 2 just moved to `absent`, `set fixed` fails with `moving from 'absent' to 'fixed' needs: seen_in_run`. No run ever saw that defect, so the only way through is to invent one.
   - **Fix:** step 3 applies to findings now `confirmed`, `regressed` or `partly-fixed`; an `absent` one stays absent.

9. "A project block with the same key wins unless it is a `candidate`. … a miss does that by itself" (README.md:222).
   - **Where it goes wrong:** when the project has a `candidate` block and the store an active one, `brief` ran the store block. A miss there promoted the project's never-run candidate instead (`check 'path-traversal' changed: Status is now mandatory (was candidate)`, ledger.py:438-482). From then on the store block is hidden.
   - **Consequence:** miss.md:13 ("Its wording failed once; do not reword it") then protects wording that no review ever ran.
   - **Fix:** in `set_check_status`, replace a project candidate with the store's copy when a store holds the key.

10. "add the miss to `Sources`" for "A block it copied from the store" (miss.md:11).
    - **Where it goes wrong:** the copy keeps the store's `Sources: F-0007, F-0011` (ledger.py:443-445). Those ids belong to another project and name unrelated or nonexistent findings here; I saw this in p2.
    - **Fix:** drop the store's `Sources:` line in the copy and start it with the miss id.

11. "no ended run had src/a/m.py in scope before 2026-11-10: the defect lay outside every review's scope, so no review missed it" (ledger.py:779-781).
    - **Where it goes wrong:** this prints even though follow-up run R-0001 had `src/a/m.py` in scope; it is excluded only because it recorded no passes. `learn` then proposes "ask why these places were in no review's scope", and miss.md:19 has the session tell the user the place "was never in scope".
    - **Fix:** word it as "no run that looked for new defects had … in scope", and say the same at learning.md:58 and miss.md:19.

12. "When the finding is `open` and the review verified it, also set it to `confirmed`" (SKILL.md:82), against README rule 4 (README.md:47), which says such a finding goes to "`confirmed` or `rejected`".
    - **Where it goes wrong:** when an imported review refuted an open finding, Record adds only a note, while the README sends it to `rejected`.
    - **Fix:** "set it to `confirmed` or `rejected` as the review's verification shows".

13. "every command stops on an identifier used twice" (README.md:66).
    - **Where it goes wrong:** `check-set` never reads the event files; in my test it went ahead and wrote checks.md. With only a duplicate run id, `list`, `report`, `show` and `block` exit 0. With only a duplicate finding id, `run-start` and `run-end` exit 0 and append events (p4).
    - **Also:** `check` adds a misleading follow-on error for the second finding's events (`F-0002: a finding in state 'confirmed' cannot move to 'confirmed'`).
    - **Fix:** run both duplicate checks for every command except `init` and `check`, or narrow the sentence.

Categories with nothing beyond the above:
- **Broken pointers:** none. README rules 2 and 5, `references/miss.md` step 4, "Record step 3 of SKILL.md", the README Commands section and strict-review's step 5/8/9 pointers all resolve. The two term mismatches ("open" and "miss") are findings 1 and 4.
- **Conditions a reader cannot judge:** only finding 5.
