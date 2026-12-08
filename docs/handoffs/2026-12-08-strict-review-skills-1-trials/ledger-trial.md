All three requests ran against `/tmp/claude-0/s/890356530693/scratchpad/trials/ledger/proj`. Only the three ledger data files changed (`checks.md`, `findings.jsonl`, `runs.jsonl`); nothing is staged or committed, and nothing under `/home/user/agent-skills` was touched.

Setup step: the ledger exists at `docs/review-ledger/`. The installed `ledger.py` and `README.md` are byte-identical to the skill's copies (`diff -q`), so there was nothing to ask about. All commands below were run from the project root with `L=docs/review-ledger/ledger.py`.

# 1. WHAT YOU DID

## Request A: record the findings from `incoming-review.md`

**Run.** The review recorded no run of its own, so I started one. Scope (`src/loans`), commit (`2dda3e2`) and date (2026-04-20) were stated; the other required flags were guesses (friction 2).

- Failed first attempt (friction 1): `python3 $L run-start --kind code --target "src/loans (review notes of 2026-04-20)" --commit 2dda3e2 --scope src/loans --independent no --entry-evidence absent --date 2026-04-20`
- Worked: `python3 $L --date 2026-04-20 run-start --kind code --target "src/loans (review notes of 2026-04-20)" --commit 2dda3e2 --scope src/loans --independent no --entry-evidence absent` → `R-0003`

**Evidence.** All three quotes are present at their cited lines at `2dda3e2` (`git show 2dda3e2:<file> | grep -n -F`).

**Matching.** `python3 $L list --path src/loans/fees.py` → F-0001 [fixed], F-0002 [rejected]. `python3 $L list --path src/loans/returns.py` → nothing.

| Item | Decision | Why |
|---|---|---|
| 1. Float for money | Recorded nothing | Same root cause as F-0002 (`rejected`, class `float-money`). No new evidence: same quote, same line. The refutation still holds at `2dda3e2` (the stored value is still rounded at `returns.py:10`, the rate is still 0.5). |
| 2. Negative days accepted again | F-0001 `fixed` → `regressed` | Same finding as F-0001. `git show 2dda3e2` shows the commit removed the `if days < 0` guard. |
| 3. `record_return` overwrites an entry | Raised as F-0003, `confirmed` | No match. New class key `overwrite-without-existence-check`, because the only check block is about numeric range. |

Commands, all with `--date 2026-04-20`:

`python3 $L --date 2026-04-20 set F-0001 regressed --json -` → `F-0001: fixed -> regressed`
```json
{"reintroduced_by": "commit 2dda3e2 (Simplify late_fee): removed the `if days < 0` guard from late_fee", "seen_in_run": "R-0003"}
```

`python3 $L --date 2026-04-20 raise --json -` → `F-0003 raised (finding, overwrite-without-existence-check) -> confirmed`
```json
{"run": "R-0003", "class": "overwrite-without-existence-check",
 "title": "A second return for the same loan replaces the stored fee",
 "anchor": "src/loans/returns.py#record_return",
 "root_cause": "record_return assigns the fee to the loan's key without checking whether an entry for that loan already exists.",
 "evidence": [{"quote": "LEDGER[body[\"loan_id\"]] = round(fee, 2)", "location": "src/loans/returns.py:10"}],
 "consequence": "A second return request for the same loan replaces the fee stored by the first one; the first fee is lost without a trace.",
 "severity": "high", "found_by": "imported-review:pass-not-recorded", "pre_existing": true, "disclosed": false,
 "then": {"to": "confirmed", "verified_by": "the reviewer who raised it (review notes of 2026-04-20)", "independent": false,
          "evidence_checked": "The review notes state: verified by calling record_return twice for the same loan; the second call replaced the first fee."}}
```
Severity, `found_by`, `pre_existing` and `confirmed` with `independent: false` are my guesses (frictions 7 and 8).

**Run end.** The review reported no check results, no passes and nothing about what it left unexamined.

- Failed first attempt: same command with `{"class": "unvalidated-input-at-boundary", "result": "not-run"}` and no `searched` → `error: check result for unvalidated-input-at-boundary needs `searched`: what was looked at` (exit 2, nothing written).
- Worked: `python3 $L --date 2026-04-20 run-end R-0003 --json -` → `R-0003 ended; 1 check results recorded`
```json
{"check_results": [{"class": "unvalidated-input-at-boundary", "result": "not-run",
   "searched": "Nothing reported. The review notes list no check results and do not mention this mandatory check. One finding of the class was reported in src/loans/fees.py (F-0001, regressed); the notes say nothing about src/loans/returns.py for this class."}],
 "not_examined": ["The review notes do not say what was left unexamined inside src/loans."], "passes": []}
```
`python3 $L check` → `Ledger is consistent.`

**What I told the user.**
- Recorded as run R-0003 (`src/loans` at `2dda3e2`, 2026-04-20).
- Item 1 was not raised again: it is F-0002, rejected on 2026-03-02, and the review brings no new evidence.
- Item 2 is F-0001 come back: now `regressed`, reintroduced by `2dda3e2`. The test `tests/test_fees.py::test_negative_days_rejected` fails at that commit.
- Item 3 is new: F-0003, `confirmed` on the reviewer's own verification, not an independent one.
- The review did not report the mandatory check `unvalidated-input-at-boundary`; I recorded it as `not-run`.
- F-0001 and F-0003 need your decision. The ledger files are changed and not committed.

**Questions I would have asked.**
1. Did the reviewer write the code under review (`--independent`)? I recorded `no`.
2. What is "entry evidence" for this review? I recorded `absent`.
3. Did the review run the mandatory check, and what did it leave unexamined in `src/loans`?
4. Which pass found item 3, and who verified it?

## Request B: the support bug as a miss

**Evidence.** The quote `fee = late_fee(body["days_late"])` is at `src/loans/returns.py:9` at HEAD (`2dda3e2`); a miss has no run and so no commit to read it at. The tool forces a miss to `confirmed`, so I reproduced it: `PYTHONDONTWRITEBYTECODE=1 python3 -c "from src.loans.returns import record_return; print(record_return({'loan_id': 1, 'days_late': 100000000}))"` → `50000000.0`.

**Matching.** The Miss task does not ask for it; I did it because README rule 2 holds for every writer. `list --path src/loans/returns.py` → F-0003 (different root cause). `list --class unvalidated-input-at-boundary` → F-0001 [regressed]. I judged it a separate finding of the same class: different anchor, and the fix recorded for F-0001 (a lower-bound guard) did not remove it. This call is arguable (friction 5).

`python3 $L raise --json -` (no `--date`, so dated 2026-12-08):
```json
{"kind": "miss",
 "found_how": "Support ticket of 2026-05-02: a borrower sent a return request with days_late 100000000 and the stored fee was 50000000.0.",
 "class": "unvalidated-input-at-boundary",
 "title": "days_late has no upper limit, so one request stores an arbitrarily large fee",
 "anchor": "src/loans/returns.py#record_return",
 "root_cause": "record_return passes days_late from the request to the fee computation after a type check only; no upper bound is enforced before it reaches arithmetic and storage.",
 "evidence": [{"quote": "fee = late_fee(body[\"days_late\"])", "location": "src/loans/returns.py:9"},
              {"quote": "RETURN_REQUEST = {\"loan_id\": int, \"days_late\": int}", "location": "src/api/schemas.py:3"}],
 "consequence": "A borrower is charged, and the system stores, a fee of any size: 100000000 days late gave a stored fee of 50000000.0.",
 "severity": "high", "found_by": "outside-review",
 "then": {"to": "confirmed", "verified_by": "findings-ledger session of 2026-12-08, reading and running the code at commit 2dda3e2", "independent": true,
          "evidence_checked": "record_return({'loan_id': 1, 'days_late': 100000000}) returned 50000000.0 at commit 2dda3e2; src/api/schemas.py:11 checks the type only, and no range check exists in record_return or late_fee."}}
```
Output:
```
F-0004 raised (miss, unvalidated-input-at-boundary) -> confirmed
  check 'unvalidated-input-at-boundary' changed: Status is now mandatory
```
`python3 $L show F-0004` gives `covered_by_runs: ["R-0001", "R-0003"]`.

**Step 3, "fill in the block now".** The block already existed, complete, `mandatory` and user-confirmed. `learning.md` says not to reword a check that was already mandatory when the class came back. So I made one hand edit, `Sources: F-0001` → `Sources: F-0001, F-0004`, and ran `python3 $L check` → `Ledger is consistent.` The tool had already replaced the Status note.

**What I told the user.**
- Recorded as miss F-0004 (high, confirmed by reproduction).
- Two earlier runs had `src/loans/returns.py` in scope: R-0001 and R-0003.
- R-0001 recorded the passes `caller`, `failure-path` and `omissions`. My best guess is `caller`, which found F-0001 in the same class on the same value; `omissions` is the other candidate. The pass names are defined nowhere.
- R-0003 recorded no passes, but the check was already `mandatory` with scope `src/` and R-0003 did not report it. Its existing "How to look" would have found this defect.
- The check stays `mandatory`. I did not reword it; the stronger form is a Learn proposal.

**Questions I would have asked.**
1. Which commit was deployed when the ticket came in?
2. Is this the same finding as F-0001 (one full range check on the day count would fix both), or a separate one as I recorded it?

## Request C: what the reviews keep finding

I read `references/learning.md`, then ran `python3 $L counters` and `python3 $L learn` (outputs in part 2). I also listed `found_by` per finding from `findings.jsonl` and ran `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -t .` → 1 failure, `test_negative_days_rejected`.

**What I told the user.**
- The reviews keep finding one class, `unvalidated-input-at-boundary`, always on the day count:
  - F-0001 was confirmed in R-0001, fixed in R-0002, and regressed at `2dda3e2`.
  - F-0004 was missed by R-0001 and R-0003.
  - Both the regression and the miss happened while the check was `mandatory`, so the check failed and I am not proposing a reworded one.
- Proposal 1, `unvalidated-input-at-boundary`: replace the review check with something a machine runs. Evidence: F-0001, F-0004.
  - Put the allowed range of each numeric field into the request schema, so `validate` rejects it before any handler.
  - Add a test that `record_return` rejects a negative and an over-limit `days_late`, shown to fail on the current code.
  - Run the test suite as a gate. `test_negative_days_rejected` already exists and fails at `2dda3e2`, so nothing stopped that commit.
  - When this exists, set the check to `mechanized` and name it in `Mechanical check`.
- Proposal 2, `overwrite-without-existence-check`: add a `candidate` check scoped to `src/loans/returns.py`. Evidence: F-0003, one occurrence. Draft block, not written:
  ```
  ### overwrite-without-existence-check

  Rule: When a handler writes into a keyed store under a key taken from the request, check that it decides what happens when the key already exists.
  Root cause pattern: A write keyed by a caller-supplied identifier replaces an existing entry without reading it first.
  How to look: In src/loans/returns.py, list every assignment into a keyed store; for each, find the read or membership test of the same key before it, and report the assignments that have none.
  Scope: src/loans/returns.py
  Status: candidate
  Sources: F-0003
  Confirmed by the user: no
  Revisit when: returns are stored where a uniqueness constraint on the loan exists
  ```
- What the reviews do not look for:
  - Only one confirmed finding names a pass (F-0001, `independent:caller`), so nothing can be read from `found_by`.
  - The miss is in a class that had a mandatory check, in a file two runs had in scope. R-0001 recorded an empty `not_examined`. R-0003 re-raised the rejected F-0002 and did not report the mandatory check, so it apparently did not start from `ledger.py brief`. Whether reviews must start from the brief is your decision.
- `float-money` has no proposal. It was raised a second time in R-0003, but the ledger keeps no count of that.

Nothing was applied; `checks.md` is unchanged by request C.

**Questions I would have asked.**
1. Do you confirm proposal 1, and what is the upper limit for `days_late`?
2. Should the test suite gate changes?
3. Do you confirm adding the candidate block for `overwrite-without-existence-check` as drafted?
4. Do you want thresholds other than 2 / 3 / 5?

# 2. LEDGER STATE

`python3 docs/review-ledger/ledger.py list`
```
F-0001 [regressed] (high) src/loans/fees.py#late_fee — Negative day count gives a negative fee [unvalidated-input-at-boundary]
F-0002 [rejected] (low) src/loans/fees.py#late_fee — Fee is computed in binary floating point [float-money]
F-0003 [confirmed] (high, pre-existing) src/loans/returns.py#record_return — A second return for the same loan replaces the stored fee [overwrite-without-existence-check]
F-0004 [confirmed] (high, miss) src/loans/returns.py#record_return — days_late has no upper limit, so one request stores an arbitrarily large fee [unvalidated-input-at-boundary]
```

`counters`
```
class | status | raised | confirmed | rejected | false positive | missed | clean runs since
---|---|---|---|---|---|---|---
float-money | no check | 1 | 0 | 1 | 0 | 0 | 0
overwrite-without-existence-check | no check | 1 | 1 | 0 | 0 | 0 | 0
unvalidated-input-at-boundary | mandatory | 2 | 2 | 0 | 0 | 1 | 0
```

`learn`
```
- overwrite-without-existence-check: write a candidate check. Reason: confirmed 1 time(s) and no check exists.
- unvalidated-input-at-boundary: propose a test, lint rule or type that removes the class. Reason: confirmed in 1 run(s) (R-0001) and missed 1 time(s); if a check was already active when it came back, do not reword the check.
```

`check`
```
Ledger is consistent.
```

Final `docs/review-ledger/checks.md`:
```
# Checks

One block per defect class. `ledger.py brief` reads the Rule, How to look,
Scope and Status lines. Edit one block at a time; never rewrite the file.

### unvalidated-input-at-boundary

Rule: When a function takes a number that comes from a request, check that its range is enforced before use.
Root cause pattern: A value from outside the module reaches arithmetic or storage without a range check.
How to look: List the functions in the changed files that receive request fields; for each numeric field, find the first use and the range guard before it.
False-positive shapes:
- The value is only type-checked by the schema: a type check is not a range check, so this is not a false positive.
- A guard exists in the function that first uses the value.
Scope: src/
Status: mandatory
Status note: miss F-0004 on 2026-12-08; earlier runs covered it: R-0001, R-0003
Sources: F-0001, F-0004
Confirmed by the user: yes (2026-03-09)
```
The diff against HEAD in this file is two lines: the Status note (replaced by the tool; it was `set after F-0001 (2026-03-09)`) and Sources (my edit).

# 3. FRICTION LOG

Items marked "(from the code)" come from reading `ledger.py` and were not exercised.

**Record**

1. **The date flag is undocumented and position-sensitive.** Record step 1 says to start the run with the review's date. The README's `run-start` row has no date argument and the skill names no flag. `--date` exists only as a global option in `ledger.py --help` and must come before the subcommand. Exact failure: `python3 docs/review-ledger/ledger.py run-start --kind code --target "src/loans (review notes of 2026-04-20)" --commit 2dda3e2 --scope src/loans --independent no --entry-evidence absent --date 2026-04-20` → `ledger.py: error: unrecognized arguments: --date 2026-04-20` (exit 2).
2. **`run-start` requires values the skill never mentions.** The skill says to ask only for a missing scope. `--kind`, `--target`, `--independent` and `--entry-evidence` are also required. "Entry evidence" is defined nowhere: not in SKILL.md, the README, `learning.md` or the tool help (which says only `present|absent|failed`). `--independent` is explained only in `--help`. For a review that arrives as a file, both are unknowable; I guessed `no` and `absent`.
3. **No rule for event dates when importing an old review.** Only the run's date is covered. I back-dated the `set`, `raise` and `run-end` events for A to 2026-04-20 to match the existing history, and left B on today's date. That is inconsistent, and nothing says which is right. The tool-written Status note carries the recording date (2026-12-08), not the ticket date.
4. **Step 3 points at the wrong place for existing class keys.** It says to reuse a key "when the root cause pattern in `checks.md` fits". `float-money` exists only in `findings.jsonl` and has no block. Followed literally, an existing key without a check is invisible and a near-duplicate gets created. Step 3 also comes before step 4, so a class is chosen for findings that then turn out to be matches.
5. **The match test is too weak for the case that mattered.**
   - `list --path <anchor path>` only shows findings anchored in the same file. The miss (anchored in `returns.py`) and F-0001 (anchored in `fees.py`) share a mechanism; I needed `list --class` to see F-0001.
   - "Would one reasonable fix remove both?" gives both answers here. F-0001's root cause reads "accepts a day count without checking its range", and one full range check would remove both. Then the skill says "do not record a second finding. Add nothing", and the miss is never recorded.
   - The Miss task does not say whether matching applies at all. I guessed "separate finding".
6. **A match that records nothing leaves no trace.** Item 1 re-raised a rejected finding. Per step 4 nothing was written: `raised` for `float-money` is still 1, and R-0003 holds no record that it re-raised a closed finding. `run-end` has no field for it. Learn therefore cannot answer "the reviews keep re-raising a settled finding".
7. **Step 5 does not cover a finding verified by the reviewer who raised it.** It names "a separate pass confirmed" → `confirmed` and "not verified" → `open`. Item 3 said "Verified by calling it twice" with no separate pass. I recorded `confirmed` with `independent: false`, which the README allows, but the skill does not say so. Counters treat it the same as an independent confirmation.
8. **Required fields the source did not supply have no rule.** The notes gave no severity, pass, consequence wording or `pre_existing`. The skill tells me to write only the root cause and class.
   - Severity: I assigned `high` from the README definitions.
   - `found_by`: the README examples have no value for an imported review with an unknown pass. I invented `imported-review:pass-not-recorded`, which pollutes the `found_by` reading that `learning.md` relies on.
   - `pre_existing` is defined against "the change under review". This review covered a directory at a commit; I guessed `true` because the line is identical at `aae02be`.
   - The format of `reintroduced_by` (commit, text) is not specified.
9. **`regressed` cannot carry a verification status.** Step 5's `open`/`confirmed` distinction has nowhere to go, so an unverified report of a reappearance becomes a `regressed` fact.
10. **Step 6 cannot be followed for an imported review that reports nothing.**
    - The skill does not say what to record for a `mandatory` check the review never mentioned. I chose `not-run`.
    - The tool rejects `not-run` without `searched`: `error: check result for unvalidated-input-at-boundary needs `searched`: what was looked at`. That field is meaningless for a check that was not run.
    - The item format of `not_examined` is undefined (paths or prose).
    - Pass names (`caller`, `failure-path`, `omissions`) occur only in existing data and are defined nowhere.
    - Nothing enforces "the review must report its result" for a mandatory check: R-0001 and R-0002 ended with empty `check_results`, and `check` accepts that.
11. **"At the commit of the run" is not checkable for existing runs.** R-0001 and R-0002 name commits `base0` and `base1`, which do not exist in the repository. `run-start` accepts any string and `check` does not validate it.

**Miss**

12. **The skill misdescribes the tool's output.** Step 2 says "The tool lists the earlier runs whose scope covered the place." `raise` printed only `check 'unvalidated-input-at-boundary' changed: Status is now mandatory`. The runs appear only in the rewritten Status note and in `covered_by_runs` under `show F-0004`.
13. **Step 3 assumes a skeleton block.** I met a complete, mandatory, user-confirmed block. "Fill in the block now … derive how to look" then contradicts `learning.md`: "Do not reword it and try again". That sentence sits in "The proposals", not in the wording section step 3 sends you to. I added the miss to Sources only; whether a hand edit of a user-confirmed block is allowed without asking is not stated.
14. **The tool overwrote the previous Status note.** `set after F-0001 (2026-03-09)` was replaced without being kept, which conflicts with the "small edits only" rule's own reasoning.
15. **The tool forces verification the Miss steps never ask for.** A miss must carry `then: confirmed` with `verified_by`, `independent` and `evidence_checked`. The Miss steps do not say to verify, who the verifier is, or whether running project code is in scope for a skill that "does not carry out a review". The README shows only `"then": {"to": "confirmed", ...}`. I ran the code myself, with `PYTHONDONTWRITEBYTECODE=1` because the project tracks its `.pyc` files.
16. **A miss has no commit.** It has no run, and findings carry no commit field, so "read the evidence at the commit of the run" and "the ledger says what was true at a named commit" do not apply. I used HEAD.
17. **"Covered by an earlier run" depends on the anchor and on request order.**
    - Coverage is path-in-scope only (from the code). The same defect anchored at `src/api/schemas.py` would print "no review missed it"; anchored at `src/loans/fees.py#late_fee` it would also list R-0002. Nothing tells you where a "no upper limit" defect lives.
    - No date or commit comparison (from the code): R-0001 at the unresolvable `base0` counts as covering. R-0003 counts only because request A ended that run before request B; in the other order the result would differ.
18. **Step 4 asks for a pass name that cannot be derived.** "Say which pass should have caught it" needs pass definitions that do not exist; `caller` versus `omissions` was a guess.
19. **The miss definition and the counter disagree (from the code).** The terms say a miss is in a place an earlier run covered, and step 5 says "no review missed it" when none did. Yet `kind: miss` still counts under `missed` and still makes `learn` propose `mandatory` in that case.

**Learn**

20. **Regressions are invisible to `counters` and `learn`.**
    - There is no regressed column, and the occurrence count is raising runs plus misses (from the code).
    - Had request B not existed, `learn` would have made no proposal for `unvalidated-input-at-boundary` after a fixed finding came back under a mandatory check (from the code; I did not run `learn` between A and B).
    - The printed reason, "confirmed in 1 run(s) (R-0001) and missed 1 time(s)", omits the regression in R-0003.
21. **"Outcome" is defined two ways.** SKILL.md: "A fix that was verified, a miss, and a decision by the user are outcomes." `learning.md`: "Two of these are outcomes that tighten: confirmed and missed." Under the first, F-0003 has no outcome, yet `learn` proposes a check for it.
22. **Unclear whether a candidate block may be written unasked.** Learn says "Apply what the user confirms". The honesty rule says "A check written by a model starts as `candidate`. It becomes `active` when the user confirms it", which implies the model may write it. I wrote nothing.
23. **"Tighten" is promised but not defined.** The Tasks table and the README's `learn` row both list it. `learn` emits no tighten proposal and `learning.md` has no rule for one. The miss suggests the block is loose (the second false-positive shape, "A guard exists in the function that first uses the value", admits a one-sided guard), but the only guidance is not to reword.
24. **Nothing tells Learn to check whether a mechanical check already exists.** `tests/test_fees.py::test_negative_days_rejected` exists and fails at `2dda3e2`. The installed block has no `Mechanical check` line (the README example shows one; `check` does not require it). `mechanized` has no meaning for a test that exists but does not gate.
25. **"Since the last time" is not recorded.** `learning.md` says to run Learn after three or more ended runs since the last time, but no learn event is stored.

**General**

26. **No guidance on what to tell the user after Record or Miss.** Record does not say whether to continue into Triage; after A and B, three high findings need a decision.
27. **No instruction to mention uncommitted changes to an existing ledger.** Setup step 4 covers only a new directory.
28. **No check for README drift.** The skill says to compare the installed `ledger.py` with its own copy, but gives no command and does not mention the installed `README.md`.