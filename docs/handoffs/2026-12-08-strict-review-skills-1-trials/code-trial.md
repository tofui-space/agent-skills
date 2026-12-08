## 1. REPORT

```markdown
# Review: branch `feature` against `main` (library loans)

**Verdict:** Not ready to merge: two confirmed high findings block. The negative-fee defect F-0001, fixed earlier, is back, and `renew` never enforces the renewal limit (F-0003). No finding was verified in a separate context.

## Basis

- Mode: code
- Scope: src/loans/fees.py, src/loans/notify.py, src/loans/returns.py, tests/test_fees.py (all four files changed by the branch, read in full); left out on purpose: src/api/schemas.py (unchanged; opened to trace guards), docs/, README.md
- Reference point: work 368d8b50d67650c549fb6ebc2184810870ada335 (`feature`); base aae02bee61aeb73b052a144333c777ea2c088bf3 (`main`, also the merge base)
- Reviewer: did not write the work; passes ran in one context. The refutation was not independent.
- Entry evidence: the author supplied no check output, only the statement "Fully tested" in the commit message. Run at entry on 368d8b5: `python3 -m unittest discover -s tests -t .` → "Ran 3 tests in 0.000s OK". The project names no build, lint or type check.
- Record: ledger at docs/review-ledger, read from `main` (identical on `feature`: `git diff --stat main feature -- docs/` is empty)
- Passes: caller, failure path, state and time, trust boundary, contract, tests as evidence, omissions, then targeted, sibling sweep and refutation; not run: none
- Run: the unit tests on the working tree at 368d8b5; a probe script against `git archive` exports of `feature` and `main` in a scratch directory (calls to `late_fee`, `record_return`, `renew`, `send_receipt`, and `record_return` with `send_receipt` patched to raise); two changed copies in the scratch directory, each followed by the test suite (fee of 0.5 for days 1 to 3; receipt call deleted)

## Findings

### F-0001 · high · Negative day count gives a negative fee (regression of a fixed finding)

- **Root cause:** `late_fee` multiplies the request's day count by the rate with no lower bound; the change removed the guard `if days < 0: raise ValueError(...)` that fixed this finding, and the request schema checks the type only.
- **Evidence:** `return max(days - GRACE_DAYS, 0) * RATE if days > 0 else days * RATE` (src/loans/fees.py:7); `fee = late_fee(body["days_late"])` (src/loans/returns.py:12); `RETURN_REQUEST = {"loan_id": int, "days_late": int}` (src/api/schemas.py:3)
- **Trigger:** `record_return({"loan_id": 1, "days_late": -3})`. `validate` accepts any `int` (src/api/schemas.py:11), and no check lies between it and the multiplication.
- **Consequence:** A fee of -1.5 is stored in `LEDGER` and returned, which credits the borrower. The commit message's statement "All inputs are validated by the request schema, so the handlers are safe" does not hold for this input.
- **Verified:** By running, in the same context: on 368d8b5 the call returned `-1.5` and left `LEDGER == {1: -1.5}`; on aae02be the same call raised `ValueError: days must not be negative`. The test that covered it, `test_negative_days_rejected` (tests/test_fees.py:10 on `main`), is deleted by the change.
- **A fix must:** make a negative `days_late` impossible to store as a fee, with a test that fails when the bound is removed.
- **Class:** unvalidated-input-at-boundary

### F-0003 · high · renew never compares the renewal count with MAX_RENEWALS

- **Root cause:** `renew` adds the request's `times` to the stored count and stores the sum without comparing it to `MAX_RENEWALS`, which is defined and never read.
- **Evidence:** `RENEWALS[body["loan_id"]] = RENEWALS.get(body["loan_id"], 0) + body["times"]` (src/loans/returns.py:24); `MAX_RENEWALS = 3` (src/loans/returns.py:7); `"""Renew a loan. A loan can be renewed at most MAX_RENEWALS times."""` (src/loans/returns.py:22)
- **Trigger:** `renew({"loan_id": 10, "times": 5})`, or four calls with `"times": 1` for one loan.
- **Consequence:** A loan is renewed without limit; the rule the function states is not applied.
- **Verified:** By running, in the same context: the first call returned `5`; the four calls returned `[1, 2, 3, 4]`. `git grep MAX_RENEWALS` at 368d8b5 finds only lines 7 and 22 of src/loans/returns.py. The one test renews once (tests/test_fees.py:17).
- **A fix must:** make a renewal that takes the count above `MAX_RENEWALS` fail, with a test at the limit and one above it.
- **Class:** stated-limit-not-enforced

### F-0004 · medium · renew accepts zero and negative `times`

- **Root cause:** The request field `times` reaches the addition in `renew` with a type check and no range check.
- **Evidence:** `RENEWALS[body["loan_id"]] = RENEWALS.get(body["loan_id"], 0) + body["times"]` (src/loans/returns.py:24); `RENEW_REQUEST = {"loan_id": int, "times": int}` (src/api/schemas.py:4)
- **Trigger:** `renew({"loan_id": 12, "times": -2})`; `renew({"loan_id": 13, "times": 0})`.
- **Consequence:** A negative `times` lowers the stored count below zero. Inference: once a limit is enforced, the same request would reset a borrower's count. `times: 0` is accepted as a renewal that changes nothing.
- **Verified:** By running, in the same context: the calls returned `-2` and `0`.
- **A fix must:** reject a `times` below 1 before the count is changed.
- **Class:** unvalidated-input-at-boundary

### F-0005 · medium · record_return discards every exception from send_receipt

- **Root cause:** `record_return` wraps `send_receipt` in `except Exception: pass`, so a failed receipt leaves no error, no log entry and no difference in the return value.
- **Evidence:** `except Exception:` / `pass` (src/loans/returns.py:16-17); `"""Send a receipt. Raises ConnectionError when the mail service is down."""` (src/loans/notify.py:2)
- **Trigger:** `send_receipt` raises. At this commit the function in the repository raises only when `fee is None` (src/loans/notify.py:3), and `record_return` never passes `None`, so no request reaches the clause today; the failure was injected for the run.
- **Consequence:** When the receipt cannot be sent, the caller gets the same result as on success and nothing records the failure. The clause also hides programming errors inside `send_receipt`. The severity rests on the next change, the one that connects a mail service, not on a path reachable today.
- **Verified:** By running, in the same context, with `src.loans.returns.send_receipt` patched to raise: `ConnectionError` → `record_return({"loan_id": 20, "days_late": 5})` returned `1.5`; `TypeError` → returned `1.5`; no output in either case. `git grep -E 'log|print\(|warn'` in src: no hits.
- **A fix must:** leave a failed receipt visible to the caller or to an operator, and let errors other than the mail failure propagate.
- **Class:** swallowed-exception

### F-0006 · medium · test_grace_period compares late_fee(2) with itself

- **Root cause:** The assertion's expected value is a second call of the function under test with the same argument, so both sides change together.
- **Evidence:** `self.assertEqual(late_fee(2), late_fee(2))` (tests/test_fees.py:12)
- **Trigger:** Any change to the fee for days 0, 1 or 2.
- **Consequence:** No test checks the grace period, the behavior the change adds; a later change can charge inside it and the suite stays green.
- **Verified:** By running, in the same context: in a scratch copy `late_fee` was changed to return `{0: 0.0, 1: 0.5, 2: 0.5, 3: 0.5, 4: 1.0}`; the suite reported "Ran 3 tests ... OK". The only other fee assertion is `late_fee(3) == 0.5` (tests/test_fees.py:9).
- **A fix must:** give the tests for days inside the grace period expected values that do not come from `late_fee`.
- **Class:** test-cannot-fail

### F-0007 · low · No test calls record_return, so the receipt on return is unchecked

- **Root cause:** The change adds the receipt call and its error handling to `record_return`, and the test module imports only `late_fee` and `renew`.
- **Evidence:** `send_receipt(body["loan_id"], fee)` (src/loans/returns.py:15); `from src.loans.returns import renew` (tests/test_fees.py:4)
- **Trigger:** Removing or breaking the receipt call.
- **Consequence:** The behavior "Returns send a receipt" can be removed with a green suite; the statement "Fully tested" does not hold for it.
- **Verified:** By running, in the same context: `git grep -E 'record_return|send_receipt|notify|LEDGER'` in tests at 368d8b5 has no hits; with the `try`/`except` block deleted from a scratch copy the suite reported "Ran 3 tests ... OK". `record_return` had no test on `main` either; the receipt behavior is new.
- **A fix must:** have a test that fails when `record_return` stops sending the receipt, and one for the failure of the receipt.
- **Class:** claimed-behavior-untested

## Unresolved

- F-0008 · `send_receipt` contains no code that sends anything: `if fee is None:` / `raise ConnectionError("mail service unavailable")` / `return True` (src/loans/notify.py:3-5). `send_receipt(22, 0.0)` returned `True`; `git grep -E 'smtp|mail|http|socket|requests'` in src finds only the docstring and the error text. Whether this is a placeholder or the intended implementation could not be established: the repository has no requirement document (docs/design is empty). What would settle it: the author's statement of which it is. If it is a placeholder, the commit message's "Returns send a receipt" is a known gap to state; if not, it is a confirmed defect.

## Checks from the record

- unvalidated-input-at-boundary (mandatory): found. Searched the functions in the changed files that receive request fields: `record_return` (`loan_id`, `days_late`), `renew` (`loan_id`, `times`), `late_fee` (`days`), `send_receipt` (`loan_id`, `fee`). `days_late`: first use src/loans/fees.py:7, no range guard before it (F-0001). `times`: first use src/loans/returns.py:24, no range guard before it (F-0004). `loan_id`: used as a dictionary key only (src/loans/returns.py:13, 24).

## Earlier findings in scope

- F-0001 (was fixed): came back; recorded as regressed, see Findings.
- F-0002 (rejected, float-money): not raised again. The premise of the rejection still holds: `RATE = 0.5` is unchanged and the stored value is still rounded. The record cites the rounding at src/loans/returns.py:10; it is now at line 13. New since the rejection: the unrounded `fee` is passed to `send_receipt` (src/loans/returns.py:15); with an integer day count and a rate of 0.5 the two values are equal.

## Not examined

- Behavior under concurrent calls of `renew` and `record_return`: the repository has no server or threading code through which a caller could be traced (`git grep -E 'thread|async|await|Lock|multiprocessing|concurrent'`: no hits outside the ledger tool).
- Whether a repeated `renew` request (a retry) may count twice, and whether `renew` must refuse a loan that was returned or does not exist: the repository has no loan registry and no requirement to check against.
- Whether the grace period means "only the days after the second are charged" (as implemented: day 3 costs 0.5) or "the full charge applies after the second day": no requirement document exists.
- Lint and type check: the project names none; none was run.
- src/api/schemas.py was opened to trace guards and was not reviewed as a target.

## Outside the scope

- src/api/schemas.py:3-4: both request schemas give a type and no range for their numeric fields. Unchanged by the branch; not investigated.
```

## 2. LEDGER

Run id: **R-0003** (kind code, commit 368d8b5, `--independent yes`, `--entry-evidence absent`).

`python3 docs/review-ledger/ledger.py list`:

```
F-0001 [regressed] (high) src/loans/fees.py#late_fee — Negative day count gives a negative fee [unvalidated-input-at-boundary]
F-0002 [rejected] (low) src/loans/fees.py#late_fee — Fee is computed in binary floating point [float-money]
F-0003 [confirmed] (high) src/loans/returns.py#renew — renew never compares the renewal count with MAX_RENEWALS [stated-limit-not-enforced]
F-0004 [confirmed] (medium) src/loans/returns.py#renew — renew accepts zero and negative `times` [unvalidated-input-at-boundary]
F-0005 [confirmed] (medium) src/loans/returns.py#record_return — record_return discards every exception from send_receipt [swallowed-exception]
F-0006 [confirmed] (medium) tests/test_fees.py#LateFee.test_grace_period — test_grace_period compares late_fee(2) with itself [test-cannot-fail]
F-0007 [confirmed] (low) src/loans/returns.py#record_return — No test calls record_return, so the receipt on return is unchecked [claimed-behavior-untested]
F-0008 [open] (medium) src/loans/notify.py#send_receipt — send_receipt contains no code that sends anything [claimed-behavior-not-implemented]
```

`python3 docs/review-ledger/ledger.py check`:

```
Ledger is consistent.
```

State of the project directory after the run:
- `docs/review-ledger/findings.jsonl` (+12 lines) and `docs/review-ledger/runs.jsonl` (+2 lines) are modified and uncommitted in the working tree, which has `feature` checked out.
- Nothing was committed, and no other tracked file changed.
- Scratch files are in `/tmp/claude-0/s/890356530693/scratchpad/review-work/`.

## 3. FRICTION LOG

**Contexts.** Every step ran in my own single context. I have no subagent tool, and the only "new session" tool cannot see the scratchpad project. The skill's "Without separate contexts" section therefore applied to the whole run.

**Time.** Wall clock between tool calls, including reasoning:

| Steps | Time | Notes |
|---|---|---|
| Skill read, 1 and 2 | about 35 s | |
| 3 and 4 | about 90 s | Includes the 150-line README |
| 5 to 8 | about 3.5 min | One rerun was my own probe bug |
| 10 | about 1 min of commands | Plus about 130 lines of hand-written JSON |
| 9 | longest single step | The report restates the same JSON content in a second format |

**No command from the skill or the README failed as written.** The only errors were in my own probe script (a missing `PYTHONPATH=.`, and a mock loop that the kernel killed for memory).

1. **Step 3 defeats step 4 in one context.** Step 3 has me run the brief before step 4, and the fallback section says only "keep the order". Run literally, the brief sits in context during the independent passes. I redirected its output to a file and opened it at step 5; the skill does not say to do this.

2. **"read both from the base branch" (step 3) has an unclear referent.** If "both" means the README and `findings.jsonl`, reading the findings before step 4 contradicts "Do not use the brief in step 4". I read the README only and let the tool read the findings.

3. **The skill's own material primes step 4.**
   - `references/code-passes.md`, read at step 4, ends with an "Example of one candidate" that is F-0001 itself: negative `days_late`, `late_fee`, `record_return`, `src/api/schemas.py`, class `unvalidated-input-at-boundary`.
   - The ledger README, which must be read at step 3 to learn the brief command, carries the same class as its example check block.
   - I had read the mandatory check's class and the regression's shape before the "independent" passes began.

4. **There is no procedure for "from the base branch".** The brief command runs on the working tree, where `feature` is checked out, and `ledger.py` has no option for a ref. I ran `git diff --stat main feature -- docs/` (empty) and ran in place. If the branch had changed the ledger, I would have had to invent a method.

5. **Step 10 contradicts Precedence.** Precedence says the reviewer changes no tracked file; step 10 writes two tracked files into the working tree of the branch under review. Neither the skill nor the README says on which branch the record is written, or whether to commit it. An author's `git add -A` would fold the review record into the change, against the spirit of README rule 7.

6. **Step 1's "project's own checks (build, type check, lint, tests)" is underspecified.**
   - The project names only unittest. `ruff`, `mypy` and `flake8` are installed but not configured, and the skill does not say whether they count. I did not run them.
   - "On the reference point" does not say whether to verify a clean tree or check anything out.
   - Running the tests writes untracked `__pycache__` (there is no `.gitignore`). That is allowed by the wording, but it dirties the tree; I set `PYTHONDONTWRITEBYTECODE=1`.

7. **The entry gate cannot see a deleted test.** The checks pass here partly because the change deleted `test_negative_days_rejected`. Nothing in step 1 compares the test list with the base.

8. **`--entry-evidence present|absent|failed` is undefined in the README.** The author supplied a claim and no output; I ran the checks and they passed. Step 1 defines entry evidence as "what the author supplied", which suggests `absent`. The report template says "checks the author supplied, or checks run at entry", which suggests `present`. I guessed `absent`.

9. **`--independent yes` overstates the run.** The tool defines it as "the reviewer did not write the work". Step 1's "Independence" also covers separate contexts. R-0003 is stored as `independent: true` although no pass or refutation was independent; only the per-finding `independent: false` shows it. `verified_by` has no documented vocabulary, so I wrote free text.

10. **Steps 9 and 10 are in the wrong order.** The template says to use the ledger's identifier, but identifiers exist only after step 10. I drafted, recorded, then filled in the ids.

11. **"Unresolved" has no ledger counterpart.** I mapped it to `open` by leaving out `then`. No documented field holds "what would settle it". The ledger wanted a severity for a candidate that is not confirmed; I guessed `medium`.

12. **Regression handling is thin.**
    - Step 8 says "Report it as one", but the finding block has no field for it. I put it in the title and under "Earlier findings in scope".
    - `set F-0001 regressed` worked with `reintroduced_by` and `seen_in_run`. The README gives no way to attach current evidence, although the old quote (`return days * RATE`, fees.py:6) no longer exists.
    - I added the undocumented keys `evidence`, `evidence_checked`, `verified_by`, `independent` and `found_by` to the `set` JSON. The tool stored them without comment, so `set` appears to accept arbitrary keys.
    - `list` and `report` still print the 2026-03 root cause and consequence.
    - `regressed` carries no verification state.

13. **The "same finding" rule gives two answers.**
    - "One reasonable fix would remove both": F-0003 (limit) and F-0004 (negative `times`) share an anchor. One guard line removes both; another reasonable fix removes one. I kept two; another reviewer would merge them, and the per-class counters would differ.
    - The template's wording rule says "One finding per root cause. Several places with the same cause are one finding". The README says a finding is "one defect at one place", matched by "root cause and anchor". F-0001 and F-0004 have the same mechanism at two anchors, so the two rules conflict. I followed the README.

14. **The trigger rule does not cover a stubbed dependency (F-0005).** "Traced through at least one real caller or shown by running it": the `except` clause cannot be reached at this commit, because the stub raises only for `fee is None`. I showed it with fault injection and marked it confirmed with the limit stated. A literal reader could equally call it unresolved under "a finding without a trigger stays unresolved".

15. **The severity table overlaps for F-0005.** "low: correct today; costly later" and "medium: will mislead the next change" both fit. I guessed `medium`.

16. **No state exists for "the pass asked, the answer is not a candidate".** The pass questions on retry, concurrency and stale state produced three thoughts: a retried `renew` counting twice, a lost update under threads, and renewing after return.
    - The skill allows only confirmed, rejected or unresolved. "Rejected" needs "refuting evidence quoted and located", which an absence (no concurrent caller) cannot supply.
    - I dropped them as non-candidates and listed them under "Not examined".
    - As a result "Raised and refuted" is empty, the instruction to record rejected candidates recorded nothing, and the next review will think through the same three again.

17. **Withholding the author's description is impossible in one context.** Step 2 has me read and list the claims; step 4 says not to give them to the passes. The fallback section does not mention this.

18. **The work of step 2 has no place in the report.** The purpose statement and the list of author claims go nowhere in the template. Two claims turned out false ("All inputs are validated … safe", "Fully tested"); I put them inside the consequence lines of findings.

19. **Seven passes over 54 lines is wasteful.** The add-when conditions are loose (a module-level dict counts as shared state; any handler counts as outside data), so "choosing the passes" chose all of them. There is no size rule outside follow-up mode. In one context the passes collapse into one reading: F-0001 was "found" by four of them, and `found_by` takes a single value, so the value I recorded is partly fiction.

20. **Sweep searches have no home.** Step 6 says to record the searches tried, including failed ones. Neither the template nor `run-end` has a place for them. They survive only in the "Verified" lines and in my notes.

21. **The scope of a diff review is unclear for unchanged definitions.** `src/api/schemas.py` is unchanged but holds the guard that every finding depends on. I recorded it as left out on purpose, read all 13 lines, and cite it as evidence in F-0001 and F-0004. The report therefore says both "left out" and "see line 11".

22. **Evidence for an absence is awkward.** README rule 1 requires a verbatim quote. A missing test (F-0007) has none; I quoted the untested call and the test's import line as a proxy. The `location` format `path:line` has no form for a multi-line quote; I gave the first line.

23. **README rule 6 cannot be carried out.** "Report the conflict and correct the entry": F-0002's refutation cites `src/loans/returns.py:10`, and the rounding is now at line 13. No command amends an entry; the only transition (`rejected` to `open` with `new_evidence`) would wrongly reopen it. I reported it and corrected nothing. Step 5 covers only findings "still open", so nothing in the skill told me to recheck a rejected finding's premise when I had not raised it again.

24. **Class keys are invented freely.** I created five: `stated-limit-not-enforced`, `swallowed-exception`, `test-cannot-fail`, `claimed-behavior-untested` and `claimed-behavior-not-implemented`. Neither document points to the existing keys before naming, and there is no vocabulary. Another reviewer will name the same defect differently, which splits the counters.

25. **`ledger.py learn` is not mentioned in step 10.** I ran it out of curiosity. It proposed four candidate checks and mechanizing `unvalidated-input-at-boundary`. Neither document says whether the reviewer writes candidate blocks into `checks.md`. I wrote none.

26. **The `passes` list in `run-end` is free-form.** Earlier runs used `caller`, `failure-path` and `omissions`. I added `targeted`, `sibling-sweep` and `refute (same context)` as guesses.

27. **Minor nits.**
    - The brief joins false-positive shapes with "; ", which gives "…not a false positive.; A guard exists…".
    - The first "false-positive shape" in `checks.md` says the shape is not a false positive, which reads oddly under that heading.
    - The README command table shows `code\|design\|follow-up` with escaped pipes when read as raw text, which is a copy-paste hazard.

28. **The record is duplicated.** The six finding blocks in the report and the six JSON objects for `raise` hold the same content in two formats, both written by hand. The tool cannot print a recorded finding in the template's block form: `ledger.py report` prints only root cause and consequence.