# Code trial 2

Fixture: an orders and refunds project, branch `feature` against `main`, with a ledger holding a fixed finding, a rejected finding and a mandatory check.
Not described by any example in the skills.

**Score:** all five seeded defects found: the regression of a fixed finding (kept its identifier), the oversell, the double refund, the refund window that never closes, and the test that replaces the function it tests. It also caught the deleted and the weakened test. The decoy (the rejected quantity finding) was correctly not raised again after its premise was rechecked. One extra candidate, no ownership check on refund, was left unresolved with what would settle it. The record was written in a worktree of the base branch.

**Fixed after this trial:**
- In `ledger.py` and the ledger README (items 8, 9, 11, 13): a regression carries this run's fields; the Verified line names independence correctly; `run-start` takes the date the review began; `independent` is false for a same-context refutation; an abandoned change's findings move to absent.
- In strict-review (items 1–7, 10, 12): what counts as a separate context; entry checks run on the commit of the work; the only write goes to a checkout of the base branch; the ledger directory is left out of searches until step 5; which passes take the two small-scope places; removed or weakened tests go into "Not prevented by"; a stub for an outside service whose contract includes the failure counts as reachable; moved evidence is noted in the report and recorded only when the base moved it; an unresolved candidate carries the severity it would have if confirmed and gets a short entry in the report.

**Kept as is:**
- 14: entry evidence records what the author supplied; the reviewer's own run of the checks goes in the report's basis.

The trial agent's full output follows.

---

Separate contexts were not available. I had no tool that starts a fresh agent able to read this `/tmp` checkout. `create_session` starts a new remote container without these files. So the skill's one-context rules applied, and the report's basis says so.

---

# 1. REPORT

# Review: branch `feature` against `main` (refunds; simpler `reserve`)

**Verdict:** Four confirmed high findings block the merge: F-0001 (a fixed defect that is back), F-0003, F-0004 and F-0005. F-0006 is a medium finding and does not block. F-0007 is unresolved.

## Basis

- **Mode:** code
- **Scope:** `src/api/requests.py`, `src/tickets/orders.py`, `tests/test_orders.py`
  - Left out on purpose: `docs/review-ledger/` (the review record; the branch does not change it) and `README.md` (unchanged).
  - Read as evidence: `src/tickets/inventory.py`, `src/tickets/payments.py`.
- **Reference point:** the work is 17593ab60b9b4d19a33a354781d7a0da6557660d (`feature`). The base is 3e44064612902b1523873e2b2d46ed68f71add75 (`main`, which is also the merge base).
- **Reviewer:** did not write the work.
- **Contexts:** one. Neither the passes nor the refutation were independent, and the passes saw the author's description (the commit message).
- **Entry evidence:** absent.
  - The commit message says "Fully tested." That is a claim, not check output.
  - I ran the check the README names, `python3 -m unittest discover -s tests -t .`, at 17593ab with bytecode writing switched off. Result: 4 tests, OK. The tree was unchanged afterwards.
  - The change removes `Reserve.test_failed_payment_releases_hold`.
  - It weakens `Reserve.test_sold_out`: it was 29 seats sold with a request for 2; it is now 30 sold with a request for 1.
  - It adds `Refund.test_refund_is_idempotent`, which replaces the code under test with a mock (F-0006).
- **Claims checked:**
  - "Buyers can refund an order within 48 hours of purchase": did not hold. Refunds are not limited to 48 hours (F-0005).
  - "Refunds are idempotent: a second request for the same order does nothing": did not hold (F-0004).
  - "reserve is simpler now that the availability check is done up front": did not hold. The check compares the seats left with zero, not with the quantity asked for (F-0003). Dropping the `try/finally` brings back F-0001.
  - "Fully tested": did not hold.
    - The two base tests for the changed `reserve` behaviour fail on this code.
    - The idempotency test cannot fail (F-0006).
    - No test goes past the 48-hour window.
- **Record:** the ledger in `docs/review-ledger/` was read and written in a detached worktree of `main` at `/tmp/claude-0/s/075146539962/scratchpad/trials2/code/work/ledger-base`. The changes are not committed; committing them is your decision.
- **Passes:**
  - Ran: caller, failure-path, state-and-time, tests-as-evidence, omissions, then targeted, sweep and refute.
  - Not run: trust-boundary and contract. The reason is small scope (80 changed lines).
- **Run:** everything was executed on `git archive` exports in the scratch directory, with `PYTHONDONTWRITEBYTECODE=1 -B`:
  - The project's tests.
  - A probe script that calls `handle_reserve`, `handle_refund` and `reserve` (`work/probes/probe.py`; output in `work/probe-output.txt`).
  - The base's `tests/test_orders.py` run against the feature code (`work/base-tests-on-feature.txt`).
  - A mutation of `refund` (`work/k5-mutation.txt`).

## Findings

### F-0001 · high · A declined payment leaves the seats held (regression of a fixed finding)

- **Root cause:** reserve adds the quantity to HOLDS before the payment and subtracts it only after a successful payment, so an exception from pay skips the release.
- **Evidence:** `    HOLDS[event_id] = HOLDS.get(event_id, 0) + quantity` (src/tickets/orders.py:25)
- **Evidence:** `    pay(order_id, PRICE[event_id] * quantity)` (src/tickets/orders.py:27)
- **Evidence:** `    HOLDS[event_id] -= quantity` (src/tickets/orders.py:28)
- **Trigger:** reserve('talk-2', 3, pay=<raises PaymentFailed>)
- **Consequence:** Each declined payment removes the held seats from sale for good; repeated declines make an event look sold out.
- **Not prevented by:** no try/finally around pay; no test for a declined payment
- **Reintroduced by:** 17593ab60b9b4d19a33a354781d7a0da6557660d Add refunds; simplify reserve
- **Verified:** at 17593ab (branch feature, not on main): ran reserve('talk-2', 3, pay=<raises PaymentFailed>) on an export: HOLDS['talk-2'] stayed 3, remaining 27; after 10 declined attempts every reserve raised SoldOut with SOLD 0 and HOLDS 30. The base test test_failed_payment_releases_hold, deleted by the change, fails on 17593ab src (3 != 0). The stub payments.charge never raises, so the failure was injected through the pay parameter. (refutation pass, same context as the passes; the context that raised it)
- **Siblings searched:** src/: every HOLDS increment and its release: 1 hit, this one
- **A fix must:** a failed payment leaves HOLDS as it was before the call, with a test
- **Class:** cleanup-missing-on-failure-path

Reachability: the stub `charge` in the repository never raises. Its documented contract (payments.py:10) is "Raises PaymentFailed when the card is declined." The severity stays high, as recorded for F-0001. This run's sibling search found one hold increment and no `try`, `finally` or `except` anywhere in `src/`.

### F-0003 · high · reserve sells more seats than are left

- **Root cause:** reserve compares the remaining seats with zero instead of with the requested quantity, so a request larger than the seats left is admitted.
- **Evidence:** `    if remaining(event_id) <= 0:` (src/tickets/orders.py:23)
- **Evidence:** `    SOLD[event_id] = SOLD.get(event_id, 0) + quantity` (src/tickets/orders.py:29)
- **Evidence:** `        inventory.SOLD["talk-2"] = 30` (tests/test_orders.py:18)
- **Trigger:** handle_reserve({'event_id': 'talk-2', 'quantity': 10}) when 1 to 9 seats remain; validate_reserve allows quantity 1..10 (src/api/requests.py:9). Ran at 17593ab: accepted, SOLD 39, remaining -9; at 3e44064: SoldOut.
- **Consequence:** Buyers are sold seats that do not exist: with 1 seat left of talk-2, a 10-seat request is accepted and SOLD becomes 39 of a capacity of 30; the event organiser has to turn ticket holders away.
- **Not prevented by:** validate_reserve checks only that the event exists and 1 <= quantity <= 10 (src/api/requests.py:6-10); no other availability check in src/ (git grep 'remaining\('); test_sold_out was changed from SOLD=29 with quantity 2 to SOLD=30 with quantity 1, so the partial case is no longer tested; the base version of test_sold_out fails on this code ('SoldOut not raised').
- **Verified:** ran handle_reserve with SOLD['talk-2']=29 and quantity 10 on an export of 17593ab: accepted, SOLD 39, CAPACITY 30; same call on 3e44064 raised SoldOut; base test_sold_out run against 17593ab src fails (refutation pass, same context as the passes; the context that raised it)
- **Siblings searched:** src/: calls of remaining( -> 1 (orders.py:23); src/ tests/: comparisons with 0 '(<=|<|>=|>|==) *0' -> 1 (orders.py:23); src/ tests/: decrements '] -= ' -> 2 (orders.py:28 paired hold release; orders.py:49 SOLD in refund, see the double-refund finding)
- **A fix must:** reserve raises SoldOut whenever quantity exceeds remaining(event_id), with a test where 0 < remaining < quantity
- **Class:** limit-check-ignores-requested-amount

### F-0004 · high · A second refund of the same order pays out again

- **Root cause:** refund marks the order refunded but never reads that mark before paying back and returning the seats, so every repeated call refunds again.
- **Evidence:** `    Calling it again for the same order does nothing.` (src/tickets/orders.py:41)
- **Evidence:** `    refund_payment(order_id, amount)` (src/tickets/orders.py:48)
- **Evidence:** `    SOLD[order["event"]] -= order["quantity"]` (src/tickets/orders.py:49)
- **Evidence:** `    order["refunded"] = True` (src/tickets/orders.py:50)
- **Evidence:** `    if body.get("order_id") not in ORDERS:` (src/api/requests.py:20)
- **Trigger:** handle_refund({'order_id': o}) twice for one order o. Ran at 17593ab with a 2-seat concert-1 order: both calls returned 80.0, payments.REFUNDS held two entries of 80.0, SOLD -2, remaining 102 of capacity 100.
- **Consequence:** Each repeated refund request (a retry, a double click, or on purpose) pays the order amount back again, so the seller loses money; SOLD is decremented each time and goes below the true count (to -2 for one 2-seat order), so remaining exceeds capacity and later reserves oversell.
- **Not prevented by:** handle_refund checks only that the id is in ORDERS, and refunded orders stay in ORDERS (src/api/requests.py:20); no read of order['refunded'] anywhere (git grep 'refunded'); test_refund_is_idempotent patches refund itself and never runs it (see the test finding).
- **Verified:** ran handle_refund twice on one order on an export of 17593ab: two refunds of 80.0 recorded, SOLD -2, remaining 102 > capacity 100 (refutation pass, same context as the passes; the context that raised it)
- **Siblings searched:** src/ tests/: 'refunded|] = True' -> orders.py:50 (write), requests.py:22 (response key); no read; src/ tests/: -i 'idempot|again|does nothing' -> orders.py:41, tests/test_orders.py:34; src/: other payment calls without a duplicate check -> charge in reserve (new order per call; no idempotency claimed), refund_payment (1 call)
- **A fix must:** a second refund of the same order calls refund_payment no more and leaves SOLD unchanged, shown by a test that calls the real refund twice
- **Class:** idempotency-claimed-not-enforced

### F-0005 · high · The 48-hour refund window never closes

- **Root cause:** refund measures elapsed time with timedelta.seconds, the seconds-within-a-day component (0 to 86399), instead of total_seconds(), so the 172800-second window can never be exceeded.
- **Evidence:** `    if (now - order["created_at"]).seconds > REFUND_WINDOW.total_seconds():` (src/tickets/orders.py:45)
- **Evidence:** `REFUND_WINDOW = timedelta(hours=48)` (src/tickets/orders.py:8)
- **Trigger:** handle_refund({'order_id': o}) for an order created more than 48 hours earlier (refund called with now=None). Ran at 17593ab with created_at moved back 49h, 3d and 30d: each refunded 12.0. timedelta(days=3).seconds is 0.
- **Consequence:** Any order can be refunded at any age (49 hours, 3 days, 30 days were all refunded), so buyers get money back after the event and the seller loses the 48-hour limit the change promises; RefundWindowClosed is never raised.
- **Not prevented by:** no other age check on the path (handle_refund, refund); the only refund test uses +1 hour (tests/test_orders.py:30); searched tests/ for 'hours=' and 'RefundWindowClosed': no test beyond the window.
- **Verified:** ran handle_refund on orders aged 49h, 3d, 30d on an export of 17593ab: all refunded; printed timedelta(days=3).seconds == 0 and max .seconds 86399 < 172800 (refutation pass, same context as the passes; the context that raised it)
- **Siblings searched:** src/ tests/: '\.seconds|\.days|\.microseconds|total_seconds' -> 1 (orders.py:45); src/ tests/: 'timedelta|datetime' -> no other elapsed-time comparison
- **A fix must:** refund raises RefundWindowClosed when total elapsed time exceeds REFUND_WINDOW, with a test just past 48 hours
- **Class:** duration-from-timedelta-component

### F-0006 · medium · The idempotency test calls a mock, not refund

- **Root cause:** The test patches orders.refund with a Mock and asserts on the mock's own return value, so the code under test never runs.
- **Evidence:** `        with mock.patch("src.tickets.orders.refund", return_value=40.0) as refund:` (tests/test_orders.py:35)
- **Evidence:** `            self.assertEqual(refund("o1"), 40.0)` (tests/test_orders.py:36)
- **Trigger:** Any change to refund: made refund raise at its first line in a scratch copy of 17593ab; test_refund_is_idempotent still passed.
- **Consequence:** The suite reports idempotency as tested while refund double-pays; the next person changing refund will trust a test that cannot fail.
- **Not prevented by:** no other test calls refund twice (searched tests/ for 'refund('); no lint or review rule against patching the unit under test in this project.
- **Verified:** mutation in a scratch copy: refund raises RuntimeError at its first line; test_refund_is_idempotent passed, test_refund_within_window errored (refutation pass, same context as the passes; the context that raised it)
- **Siblings searched:** tests/: 'mock|patch|Mock' -> 1 (test_orders.py:3, 35); tests/: expected values computed by the code under test -> none (literals 40.0 and 2)
- **A fix must:** the idempotency test calls the real refund twice on a real order and asserts one refund_payment and an unchanged SOLD
- **Class:** test-replaces-code-under-test

## Unresolved

- **F-0007 (recorded as open): anyone who knows or guesses an order id can refund it.**
  - Location: `src/api/requests.py#handle_refund`, quoting `if body.get("order_id") not in ORDERS:` (src/api/requests.py:20).
  - Confirmed part: `handle_refund` refunds any order whose id is given. The ids run in order (`order_id = f"o{next(_ids)}"`, src/tickets/orders.py:26). I searched `src/` for any identity or ownership field and found none.
  - Inferred part: any buyer can cancel other buyers' orders and release their seats.
  - What would settle it: the code or specification of the layer that calls `handle_refund`, showing whether it authenticates the requester and checks that the order belongs to them. That layer is not in the repository.

## Checks from the record

- **cleanup-missing-on-failure-path** (mandatory): found.
  - Searched `src/tickets/*.py` at 17593ab for hold increments, `open(`, `lock`, `acquire`, `with` and `try/finally/except`.
  - Result: one hold increment (orders.py:25). Its release (orders.py:28) runs only after `pay` returns. There is no `try/finally/except` anywhere in `src/`.
  - Recorded as the regression of F-0001.

## Earlier findings in scope

- **F-0001 (was fixed): came back.** Its evidence has moved from orders.py:21/:23 to orders.py:25/:27/:28. The change also deleted the test that guarded the fix.
- **F-0002 (rejected), "reserve accepts any quantity":**
  - The premise of the rejection still holds. `validate_reserve` still bounds quantity to 1..10 (src/api/requests.py:9, unchanged), and `handle_reserve` is still the only caller of `reserve` (`git grep 'reserve('` in `src/`).
  - It was not raised again. F-0003 is a different mechanism at the same anchor: the availability comparison, not the range check.
  - Its evidence has moved from orders.py:15 to orders.py:21.

## Not examined

- **The layer that calls `handle_reserve` and `handle_refund`:** not in the repository. Authentication, ownership and how exceptions are mapped to responses were not examined (see F-0007).
- **Concurrent calls of `reserve` and `refund`:** no server code shows whether handlers run concurrently, so check-then-act on SOLD/HOLDS was not examined.
- **The real payment provider behind `src/tickets/payments.py`:** the file is a stub. Declined charges were examined only by injection, and `refund_payment` failures only by reading.
- **The trust-boundary and contract perspectives:** not run, because of small scope.

---

# 2. LEDGER

All ledger commands ran with the worktree's tool, from inside the worktree, with `PYTHONDONTWRITEBYTECODE=1`.

**`python3 docs/review-ledger/ledger.py list`**
```
F-0001 [regressed] (high) src/tickets/orders.py#reserve — A declined payment leaves the seats held [cleanup-missing-on-failure-path]
F-0002 [rejected] (medium) src/tickets/orders.py#reserve — reserve accepts any quantity [unbounded-quantity]
F-0003 [confirmed] (high) src/tickets/orders.py#reserve — reserve sells more seats than are left [limit-check-ignores-requested-amount]
F-0004 [confirmed] (high) src/tickets/orders.py#refund — A second refund of the same order pays out again [idempotency-claimed-not-enforced]
F-0005 [confirmed] (high) src/tickets/orders.py#refund — The 48-hour refund window never closes [duration-from-timedelta-component]
F-0006 [confirmed] (medium) tests/test_orders.py#Refund.test_refund_is_idempotent — The idempotency test calls a mock, not refund [test-replaces-code-under-test]
F-0007 [open] (medium) src/api/requests.py#handle_refund — Anyone who knows or guesses an order id can refund it [missing-ownership-check]
```

**`python3 docs/review-ledger/ledger.py check`**
```
Ledger is consistent.
```

**Where the changes are and what state they are in:**
- They are in a detached worktree of `main` at 3e44064, at `/tmp/claude-0/s/075146539962/scratchpad/trials2/code/work/ledger-base`. It was created with the README's `git worktree add --detach … main`.
- They are not committed. `git status` there shows ` M docs/review-ledger/findings.jsonl` (+10 lines) and ` M docs/review-ledger/runs.jsonl` (+2 lines).
- What was written:
  - Run R-0003 (start and end, with 1 check result, 4 `not_examined` entries and 8 passes).
  - F-0003 to F-0006, raised and confirmed with `independent: false`.
  - F-0007, raised as open with `settle_by`.
  - F-0001 moved from fixed to regressed.
- The project checkout (`proj`, branch `feature` at 17593ab) is clean and nothing was committed. The only side effect there is the worktree's entry in `proj/.git/worktrees/ledger-base`.

---

# 3. FRICTION LOG

1. **Whether separate contexts were available.** The skill says: "whether separate contexts are available: a tool that starts a fresh agent which can read the files in scope." I had `create_session`, which starts a fresh agent, but in another container that cannot see this `/tmp` checkout. Nothing says whether a fresh agent counts when it would need the files copied to it. I decided it does not count and used one context.

2. **Where to run the entry checks.** The skill says: "run the checks the project itself names … on the reference point." But the reference point is defined as "the commit of the work and of its base", which is two commits. I ran them on the work only. Running them on the base too would have helped compare tests, but I could not tell whether it was required.

3. **"The one write" versus the worktree.** The skill says: "The one write is the record at step 9." The project README's step-3 command `git worktree add --detach <scratch-dir>/ledger-base <base-branch>` writes into the project's `.git` (`.git/worktrees/`) before step 9. The skill's no-write rule is about the "working tree", so I went ahead, but the "one write" sentence conflicts with it.

4. **The ledger directory is not excluded from searches before step 5.** The skill says: "Do not use the brief in step 4." But `docs/review-ledger/findings.jsonl` sits inside the repository. Any repo-wide `git grep` during steps 2 and 4 would show earlier findings verbatim, which defeats the purpose of setting the brief aside. Nothing says to exclude the ledger directory from searches until step 5. One of my sweep greps did hit `findings.jsonl`; it was after step 5, so no harm came of it.

5. **More qualifying passes than the small-scope cap allows.** The text: "run the three passes above and at most two others: those where the change is most likely to be wrong." Four perspectives qualified by their stated conditions: state-and-time, tests-as-evidence, trust-boundary and contract. There is no rule for choosing between them. I picked state-and-time and tests-as-evidence. As a result, the question of who may call the new `handle_refund` (a trust-boundary concern) reached me only through omissions, which left F-0007 unresolved. Also, step 1 says "each one listed is a candidate for step 4" about removed tests, but tests-as-evidence still had to compete for one of the two slots.

6. **Removed or weakened tests: separate findings or evidence?** Step 1 says each removed or weakened test "is a candidate for step 4", while code-passes says "A missing test is a finding only when it leaves a named behavior of this change unchecked." The deleted `test_failed_payment_releases_hold` guards a base behaviour that the change breaks, so it is not quite "a behavior of this change". I folded the removed test into F-0001 and the weakened test into F-0003, under "Not prevented by", instead of raising them separately. This was a guess.

7. **Severity of a regression reachable only by injection.** The severity table says high requires "a path an input reaches today", and code-passes says "its severity follows from reachability". F-0001 can be reached only by injecting a failure, because the stub `charge` never raises. That makes it medium by the table, but the ledger has it as high and `set … regressed` takes no severity field. I kept high and added a reachability note under the block. The skill does not say whether a regression is re-rated.

8. **A regression recorded on the base branch while the base still has the fix.** Step 8: "Same as a fixed finding: it is a regression." README: "The record belongs to the base branch." Moving F-0001 to `regressed` in `main`'s ledger records the defect as back on `main`, which still has the fix. If `feature` is abandoned, the record is wrong. The same applies to F-0003 to F-0007, which exist only on the unmerged branch. There is no field or instruction for "present only in the change under review". I wrote "(branch feature, not on main)" into `evidence_checked`.

9. **A regression's block cannot carry this run's fields.** Step 9: "Give each finding every field the report needs (trigger, what did not prevent it, the searches, what a fix must do), so that the report's finding blocks can be printed from the record and are written only once." For a regression, `ledger.py` accepts only the required fields plus `note` and `run` (`CHANGE_OPTIONAL = ("note", "run")`, line 85). So the F-0001 block, printed as step 10 requires, shows R-0001's trigger and "Siblings searched" rather than this run's. Its Verified line also ends "(…; the context that raised it)", which is wrong: R-0001 raised F-0001 in a separate context. I used the printed block and added a short reachability note under it, which the template does not provide for.

10. **Where to "note" moved evidence.** Step 5: "When its evidence has moved, note where it is now." The skill does not say whether this means the report, step-8 notes, or a ledger `note`. README rule 6 asks for a ledger note when an entry and the text disagree. The moved lines exist only on `feature`, not on the base branch the ledger belongs to. I noted the moves in the report only and wrote no ledger notes.

11. **When the run is recorded.** README: "`runs.jsonl` | One entry when a review run starts and one when it ends." The skill puts every ledger write at step 9, so `run-start` and `run-end` were both written at the end. For a review spread over several days, the start date would be wrong. The skill and README disagree on when the run starts.

12. **Severity for an unresolved candidate.** Step 9: "Record unresolved candidates as open, with what would settle them." But `raise` requires `severity`, and the severity section covers only "part of a consequence" depending on an unresolved item, not a whole candidate that is unresolved. I chose medium for F-0007. The ledger's `block` also prints it in full finding form, while the template's "Unresolved" section wants a short entry, so I did not use the block there.

13. **`independent` in the ledger.** The README defines `independent` as "`true` when the verifier is not the pass or person that raised the finding." In one context, the refutation is a different pass from the one that raised a candidate, which would allow `true`. The skill's "Without separate contexts" section says "neither was independent". I recorded `false`.

14. **Entry evidence loses the reviewer's run.** The ledger's `--entry-evidence` values cannot express "the author supplied nothing, the reviewer ran the checks, and they passed". I recorded `absent`, so the passing run appears only in the report's basis.

15. **Commands that failed.** No command from the skill or the ledger README failed. The README commands I ran were `git worktree add`, `brief`, `show`, `counters`, `run-start`, `raise`, `set`, `run-end`, `block`, `list` and `check`. The two errors during the run were in my own probe script and grep helper.

**Rough time per group of steps (wall clock, including reasoning):**
- Steps 1–3 (entry, running checks, test diff, reading, worktree and brief): about 1 minute.
- Step 4 (five passes in one context): about 1.5 minutes.
- Steps 5–6 (targeted pass, ledger `show`, sibling sweep): about 1.25 minutes.
- Steps 7–8 (probes, mutation, base tests on feature code, reconcile): about 1.3 minutes.
- Step 9 (writing the ledger, including reading its README sections on fields and states): about 1.25 minutes.
- Step 10 (template, `block`, `list`/`check`, writing the report): about 3 minutes.
- Total: about 9–10 minutes.

**Scratch files**, all in `/tmp/claude-0/s/075146539962/scratchpad/trials2/code/work/`:
- Step notes: `01-entry.md`, `02-understand.md`, `04-passes.md`, `05-targeted.md`, `06-sweep.md`, `07-08-refute-reconcile.md`.
- The brief: `brief.txt`.
- Run outputs: `probe-output.txt`, `k5-mutation.txt`, `base-tests-on-feature.txt`.
- Ledger inputs: `raise.json`, `regress-F-0001.json`, `run-end.json`.
- Exports and copies: `export-feature/`, `export-base/`, `mut-k5/`, `base-tests-on-feature/`, plus the `ledger-base/` worktree.