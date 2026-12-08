# Ledger trial 2

Fixture: a billing project with a ledger of three earlier runs. Tasks: import an outside review (a regression, a closed finding raised again, an unsupported item, a new finding), record a miss outside the check's Scope, and run Learn.
Not described by any example in the skills.

**Score:** every expected decision was made: the regression kept its identifier, the closed finding was not re-raised and got a raised-again note, the unsupported item was not recorded, the miss was matched to its class, the check became mandatory, and Learn proposed widening the Scope and mechanizing the class.

**Fixed after this trial** (in `ledger.py`, the ledger README and SKILL.md):
items 1–12 and 15–18 of the friction log below, plus the tool bugs it exposed: `introduced_by` given as `<sha> <subject>` was not parsed; the tool wrote a Status note into a block whose status did not change; unset flags were stored as defaults; the widen proposal listed findings inside the Scope as evidence; a warning printed before the raise line.
For item 8, the tool now lists only runs that could have seen the defect (scope, date, the file at the run's commit, `introduced_by` ancestry). For item 15, SKILL.md now gives the `stale` criterion the tool uses: still open after two later runs.

**Kept as is:**
- 13: rewording a check stays the user's decision; learning.md allows two non-rewording changes.
- 14: a class with no check has nothing to narrow; the brief lists its closed findings with "raised again N time(s) since", which is what stops the next review.

The trial agent's full output follows.

---

## 1. WHAT YOU DID

### Setup (before A)
- I searched for `**/review-ledger/findings.jsonl` and found `docs/review-ledger/`. I read its `README.md`.
- `cmp docs/review-ledger/ledger.py <skill>/scripts/ledger.py` gave exit 0, and `cmp docs/review-ledger/README.md <skill>/assets/README.md` gave exit 0. Both installed files are identical to the skill's copies.
- I ran `ledger.py --help` and `--help` for run-start, run-end, raise, set, note, list, brief, learn and check-set. They printed usage only.
- `check` printed `Ledger is consistent.`
- `list` printed:
  ```
  F-0001 [fixed] (high) src/billing/invoice.py#total — Invoice total adds amounts in different currencies [currency-mixed-without-conversion]
  F-0002 [rejected] (high) src/billing/gateway.py#charge_with_retry — charge_with_retry can charge a customer twice [retry-repeats-side-effect]
  ```
- `counters` listed two rows: currency-mixed-without-conversion (mandatory, 1 raised, 1 confirmed) and retry-repeats-side-effect (no check, 1 raised, 1 rejected).

### A: import `notes/review-2026-05-10.md`
- **Where to write:** the reviewed commit a8fdabc is on main, so I wrote the ledger in place.
- **Run.** `--date 2026-05-10 run-start --kind code --target "billing, review notes of 2026-05-10" --commit a8fdabc806964bad658c35aa7efce008180fa9b3 --scope src/billing/ --independent unknown --contexts unknown --entry-evidence unknown` printed `R-0003`. The notes state the scope. They say nothing about independence, contexts or entry evidence, so I recorded `unknown` for all three.
- **Evidence.** I read each cited file with `git show a8fdabc:<path>`.
  - Item 4 (`log.info("charging card %s", card)` at gateway.py:9): line 9 is blank at a8fdabc. `git grep` over every commit finds the string only in the notes file. I did not record it and would return it to the reviewer as unsupported.
- **Matching.** `list --path` for gateway.py printed F-0002 [rejected]; for invoice.py, F-0001 [fixed]; for proration.py, nothing. `list --class` for both existing classes printed one line each. I also ran `show F-0002` and `show F-0001`, which print the JSON history.
- **Item 1 → F-0002.** Same mechanism at the same anchor. Nothing new: at a8fdabc the idempotency-key lines 5–7 are unchanged.
  - `--date 2026-05-10 note F-0002 --json work/a-note-F0002.json` printed `F-0002 [rejected]: note recorded (raised again)`.
- **Item 2 → F-0001, which came back.**
  - On a `git archive` copy of a8fdabc in scratch, `total([(10,"EUR"),(10,"USD")])` returned 20. On da4059a it returns 19.0.
  - `git log -p` shows a8fdabc "Simplify invoice total" removed `to_eur` and deleted `test_total_mixed_currencies`.
  - `set F-0001 regressed --json work/a-set-F0001-regressed.json` (reintroduced_by a8fdabc…, seen_in_run R-0003, independent true, today's date) printed `F-0001: fixed -> regressed`.
- **Item 3 → new finding F-0003.**
  - No class fit, so I created `rounded-parts-do-not-sum-to-whole`.
  - I assigned severity medium here; the review gave none.
  - found_by is `review`, pre_existing is left out, and the state stays open because the reviewer did not try it. settle_by is the reviewer's suggested test. I did not run it, because the skill says not to upgrade the review's verification.
  - `--date 2026-05-10 raise --json work/a-raise-proration.json` printed `F-0003 raised (finding, rounded-parts-do-not-sum-to-whole)`.
- **End of run.** `--date 2026-05-10 run-end R-0003 --json work/a-run-end-R0003.json` recorded currency-mixed-without-conversion as `not-run` with reason "not reported by the review", not_examined as ["not stated by the review"], and passes as []. It printed `R-0003 ended; 1 check results recorded`.
- `list` and `check` (consistent) and `report` followed. `report` lists F-0001 under high and F-0003 under medium, and prints `Totals by state: open 1, regressed 1, rejected 1`.
- **What I would have told the user:**
  - Run R-0003 was recorded.
  - Item 1 matches F-0002, which was rejected because of the idempotency key. I added a raised-again note.
  - Item 2 is F-0001 again: it regressed in a8fdabc, which also deleted the test.
  - Item 3 is new as F-0003, open, with severity medium assigned by me.
  - Item 4 was not recorded because its quote does not exist.
  - Needs a decision: F-0001 (high, regressed, needs a fix) and F-0003 (medium, open: verify, dismiss or leave). I would offer Triage.
  - `findings.jsonl` and `runs.jsonl` changed and are not committed.
- **Questions I would have asked:**
  - To the reviewer: where does the item 4 quote come from?
  - Triage: F-0003 verify, dismiss or leave open?

### B: support ticket of 2026-06-03
- **Verify.**
  - The ticket does not name a commit, so I read the code at HEAD 5bd6385, which is also the last commit before 2026-06-03. The line is `addons.py:5 return plan_price + sum(price for price, currency in addons)`.
  - On a scratch copy, `addon_total(20,"GBP",[(10,"USD")])` returned 30. The expected value is about 27.83 GBP at the rates in `rates.py`.
  - No caller of `addon_total` exists in the repository.
  - `git log -S` points to 7d29b98 "Add-ons for plans".
  - The working tree was unchanged afterwards (`git status`).
- **Match.** `list --path src/billing/addons.py` printed nothing. `list --class currency-mixed-without-conversion` printed only F-0001. Same mechanism at another anchor means a new finding.
- **Raise.** `raise --json work/b-raise-miss.json` (kind miss, found_by outside-review, found_on 2026-06-03, introduced_by "7d29b98… Add-ons for plans", commit 5bd6385, then: confirmed, independent true) printed:
  ```
  F-0004 raised (miss, currency-mixed-without-conversion) -> confirmed
    earlier runs had one of these places in scope (src/billing/addons.py):
    - R-0001 2026-03-02 at de4598655fa8ba2665817e40de04b689e3a69760; passes: caller, failure-path, omissions, sweep, refute (commits not comparable; covered by date and scope only)
    - R-0003 2026-05-10 at a8fdabc806964bad658c35aa7efce008180fa9b3; passes: none recorded (commits not comparable; covered by date and scope only)
    check 'currency-mixed-without-conversion' changed: Status is now mandatory (was mandatory)
  ```
  - R-0001 is wrong: `git show de45986:src/billing/addons.py` gives `fatal: path ... exists on disk, but not in 'de45986'`.
  - I probed on a scratch copy of the project. With introduced_by given as a bare sha (full or short), the tool listed only R-0003.
- **checks.md.** The block was already mandatory and user-confirmed, so I only added F-0004 to Sources with Edit (`Sources: F-0001, F-0004`).
  - The tool had appended a `Status note` naming R-0001. I left it, because the skill forbids changing a confirmed block without asking.
- `note F-0004 --json work/b-note-F0004.json`, explaining that R-0001 could not have covered the place, printed `F-0004 [confirmed]: note recorded`. `check` printed `Ledger is consistent.`
- **Pass that should have caught it:** R-0003 recorded no passes, so I cannot name one. R-0001 is a false listing.
- **What I would have told the user:**
  - F-0004 is a high-severity miss, confirmed by reproduction.
  - R-0003 had `src/billing/` in scope and missed it, but it recorded no passes.
  - The check stayed mandatory. Its Scope (`src/billing/invoice.py`) never covered `addons.py`.
  - Sources were updated. The tool's Status note wrongly names R-0001.
  - Widening the Scope and mechanizing belong to Learn, which I offered.
  - `findings.jsonl` and `checks.md` changed and are not committed.
- **Questions I would have asked:**
  - Which commit was live on 2026-06-03?
  - May I correct the Status note that names R-0001?
  - Run Learn now?

### C: "What do the reviews keep finding, and what should we change?"
- I read `references/learning.md`, then ran `counters` (table in part 2) and `learn`, which printed:
  ```
  No earlier learn recorded. Ended runs: 3.

  - currency-mixed-without-conversion: widen Scope to include src/billing/addons.py. Evidence: confirmed outside the check's scope: F-0001, F-0004.
  - currency-mixed-without-conversion: propose a test, lint rule or type that removes the class; first look for one that exists but does not gate. Evidence: 3 occurrences: confirmed in 1 run(s) (R-0001), missed 1 (F-0004), regressed 1 (F-0001); it came back while a check existed, so do not reword the check.
  ```
  It appended `{"event":"learn","proposals":2,...}` to `runs.jsonl`.
- **Searching for an existing guard.**
  - The project has no CI or other gate.
  - `tests/test_billing.py` has no mixed-currency test, because a8fdabc deleted it.
  - In scratch, the deleted test and a new `addon_total` mixed-currency test both fail on the current code (20 != 19.0; 30 != 27.83). The deleted test passes on da4059a.
- `brief --paths src/billing/` lists the closed F-0002 with its refutation. `stale` printed `Nothing stale.`
- I ran two `learn --dry-run` probes on a scratch copy. With the Scope widened, the widen proposal disappears.
- **What I would have told the user:**
  - **The class that keeps coming back is currency-mixed-without-conversion**, with 3 occurrences:
    - found in R-0001 (F-0001) and fixed in da4059a;
    - reintroduced by a8fdabc, together with the deletion of its test;
    - found at a new anchor by a customer (F-0004) after R-0003 had `src/billing/` in scope.
  - **The double-charge retry (F-0002)** has been raised twice and refuted both times. There is no check, so the rules propose nothing; the brief already shows it as closed.
  - **The proration rounding (F-0003)** is unverified.
  - **Proposal 1, Widen:** change the Scope of currency-mixed-without-conversion from `src/billing/invoice.py` to `src/billing/invoice.py; src/billing/addons.py`. It rests on F-0001 and F-0004. Awaiting yes; not applied.
  - **Proposal 2, Mechanize** (rests on F-0001 and F-0004):
    - Strongest form: a Money value type that refuses to add two currencies.
    - Minimum form: restore `test_total_mixed_currencies`, add an `addon_total` mixed-currency test (both shown to fail on the defect), and make the unittest run a merge gate, which does not exist today.
    - Set the check to `mechanized` once the gate exists. Awaiting yes.
  - **Reading of `found_by`:** the only review-confirmed finding came from R-0001's caller pass. R-0003 recorded no passes, no not-examined list and unknown independence, so the ledger cannot say why it missed `addons.py`. Recording passes is the user's decision.
  - `runs.jsonl` changed (the learn record) and is not committed.
- **Questions I would have asked:**
  - Yes or no to the widen proposal.
  - Which mechanized form, and who adds a CI gate?

Scratch files are under `/tmp/claude-0/s/075146539962/scratchpad/trials2/ledger/work/`: the a-*.json and b-*.json inputs, `probe/`, `probe-tests/probe_mixed_currency.py`, and `tree-a8fdabc/`, `tree-HEAD/`, `tree-da4059a/`. Nothing was committed. The project's diff touches only `docs/review-ledger/{checks.md,findings.jsonl,runs.jsonl}`.

## 2. LEDGER STATE

`list`
```
F-0001 [regressed] (high) src/billing/invoice.py#total — Invoice total adds amounts in different currencies [currency-mixed-without-conversion]
F-0002 [rejected] (high) src/billing/gateway.py#charge_with_retry — charge_with_retry can charge a customer twice [retry-repeats-side-effect]
F-0003 [open] (medium) src/billing/proration.py#prorate — Prorated parts of a month may not add up to the monthly price [rounded-parts-do-not-sum-to-whole]
F-0004 [confirmed] (high, miss) src/billing/addons.py#addon_total — addon_total adds add-on prices in another currency to the plan price without converting them [currency-mixed-without-conversion]
```
`counters`
```
class | status | raised | confirmed | rejected | false positive | raised again | missed | outside scope | regressed | clean runs since
---|---|---|---|---|---|---|---|---|---|---
currency-mixed-without-conversion | mandatory | 2 | 2 | 0 | 0 | 0 | 1 | 0 | 1 | 0
retry-repeats-side-effect | no check | 1 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0
rounded-parts-do-not-sum-to-whole | no check | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0
```
`learn --dry-run`
```
Last learn: 2026-12-08, after R-0003. Ended runs since: 0.

- currency-mixed-without-conversion: widen Scope to include src/billing/addons.py. Evidence: confirmed outside the check's scope: F-0001, F-0004.
- currency-mixed-without-conversion: propose a test, lint rule or type that removes the class; first look for one that exists but does not gate. Evidence: 3 occurrences: confirmed in 1 run(s) (R-0001), missed 1 (F-0004), regressed 1 (F-0001); it came back while a check existed, so do not reword the check.

(dry run: not recorded as a learn session)
```
`check`: `Ledger is consistent.`

Final `checks.md`:
```
# Checks

One block per defect class. `ledger.py brief` reads the Rule, How to look,
Scope and Status lines. Edit one block at a time; never rewrite the file.

### currency-mixed-without-conversion

Rule: When code adds or compares money amounts, check that they are in one currency first.
Root cause pattern: Amounts that carry a currency are added or compared without converting them to one currency.
How to look: In the changed files, find every sum, comparison or difference of amounts; for each, trace where each operand gets its currency and check that a conversion runs before the operation.
Scope: src/billing/invoice.py
Status: mandatory
Status note: set by the team after F-0001 (2026-03-09)
Status note: miss F-0004, came to light 2026-06-03; earlier runs covered it: R-0001, R-0003
Sources: F-0001, F-0004
Confirmed by the user: yes (2026-03-09)
```

## 3. FRICTION LOG

1. **Who verifies a regression.**
   - Record step 3 says "Check the report as in step 2 and with any reproduction it gives. If it holds, `set` the finding to `regressed` with the current evidence and who verified it."
   - Step 6 says "Carry over the verification the review did. Do not upgrade it."
   - It is unclear whether the `regressed` verifier is the reviewer (independent false, review date) or this task (independent true, today). The README's Dates section points both ways: "their verification by the reviewer" gets the review date, and "a verification done now" gets today.
   - I re-ran the reproduction and recorded myself as verifier with today's date. As a result the regressed event is dated 2026-12-08 while seen_in_run R-0003 is dated 2026-05-10.
   - Also unclear: the README says "`evidence` on `regressed`: the quotes and locations as they are now". "Now" could mean at the run's commit or at today's HEAD. Here they coincide.
2. **Check result for a found class.** Record step 7 says: "For a `mandatory` check in scope that the review does not mention, record `not-run` with the reason 'not reported by the review'".
   - The review never names the check, but its item 2 is exactly that class at the check's Scope. Recording `not-run` for a run that found the class is misleading; recording `found` would claim the review ran the check's How to look.
   - I followed the literal text. I do not know how `not-run` feeds "clean runs since".
3. **Date of a raised-again note.** The README's Dates section lists what takes the review's date as "its findings, their verification by the reviewer, its check results". A raised-again note is not listed. I dated it 2026-05-10.
4. **Unrequested `pre_existing` and `disclosed`.**
   - The skill says "Set `pre_existing` only when the review was of a change", and the README says "Leave it out for a review that has no change".
   - I left it out of F-0003 and F-0004, yet the stored raise events contain `"pre_existing": false` and `"disclosed": false`. The tool writes defaults the docs say to omit.
5. **The `introduced_by` format is unspecified and fails silently.**
   - Miss step 3 says to give `introduced_by` "when the commit that introduced it can be found (`git log -S ...`)". The README formats `reintroduced_by` and `fix_ref` as "`<sha> <subject>`", so I used that form.
   - The tool then printed "(commits not comparable; covered by date and scope only)" and listed R-0001, whose commit predates `addons.py`. It gave no warning that it could not parse the value.
   - In a scratch copy, a bare sha (full or short) works and lists only R-0003.
   - The wrong list is now frozen in F-0004 (`"covered_by_runs": ["R-0001", "R-0003"]`) and in checks.md. No command corrects a raise, so I could only add a note.
6. **The tool edits a confirmed block.**
   - Miss step 4 says "A block that was already `mandatory`: add the miss to `Sources` and nothing else" and "Change nothing else in a block the user confirmed without asking." The README says "`Status note:` lines are added by the tool when the status changes".
   - Yet `raise` printed "Status is now mandatory (was mandatory)" and appended a Status note, carrying the wrong R-0001, to the user-confirmed block. I left the line.
7. **No branch for a miss outside the check's Scope.**
   - Miss step 4's branches assume the check covered the place. Here the check was mandatory but scoped to `src/billing/invoice.py`, and the miss is in `addons.py`.
   - The step's reason, "The check failed while it was required", is false in this case. The fitting change (widen Scope) is what "nothing else" forbids.
   - The tool's "earlier runs covered it" means run scope, not check scope, and the text does not tell the two apart.
   - I added Sources only and left widening to Learn.
8. **What to do with a wrongly listed run.** Miss step 5 says "For each run the tool listed, name the pass among its recorded passes whose question covers this defect." It gives no guidance when a listed run could not have seen the code. R-0001's "sweep" pass would have been a tempting, wrong answer. I named none.
9. **Whether Miss chains into Learn.**
   - The task table says Learn runs when "a miss was recorded", and Miss step 4 says "propose a stronger form under Learn".
   - Miss step 7 ("Tell the user ...") neither runs nor offers Learn. I offered it.
10. **Miss verification gaps.**
    - Step 1 says "at the commit where the defect was seen, or at the current commit when that is not known". It does not say whether mapping the ticket date to a commit with `git log --until` counts as known. I used HEAD.
    - It also does not say whether reproducing the function suffices when no caller links it to the billed amount. I confirmed it and recorded that gap in `evidence_checked`.
11. **Wrong evidence in the widen proposal.** `learn` printed "widen Scope to include src/billing/addons.py. Evidence: confirmed outside the check's scope: F-0001, F-0004." F-0001 (`src/billing/invoice.py#total`) is inside `Scope: src/billing/invoice.py`. The proposal itself is right: it disappears once the Scope is widened.
12. **"Feasible" is undefined.**
    - learning.md says "try these forms in order and stop at the first one that is feasible". SKILL Learn step 4 and the tool say "propose a test, a lint rule or a type", in a different order.
    - A Money type is feasible but much larger than a test plus a gate. I presented both, type first.
    - learning.md also says "Propose making it a gate". This project has no gate mechanism at all, so the proposal is to create CI, a larger decision the text does not anticipate.
13. **No rewording even when the wording does not apply.** The rule "do not reword the check" blocks fixing How to look's "In the changed files". That wording does not apply to a module review like R-0003: it is inapplicable, not merely weak. I mentioned it as an observation only.
14. **No proposal for noise without a check.** learning.md's proposals all need a check or a confirmation. A class raised twice and refuted twice with no check (retry-repeats-side-effect) gets nothing. The README says the raised-again count "tells the next learning step that the check is noisy", but there is no check. I reported it as covered by the brief's Closed list.
15. **`stale` criteria.** `stale` printed "Nothing stale." although F-0003 has been open and unverified since 2026-05-10 with no run since. The skill says `stale` reports "findings left unverified", and its criterion is not stated.
16. **Command order in Record step 3.** It says to run `list --class <key>` "for the class it most likely has" before step 4, which is where the skill says to run `counters` to learn the keys in use. I ran `counters` first.
17. **"Nothing else" in a raised-again note.** Record step 3 says "record a note with `"raised_again": true` and nothing else". The note schema is {"text","run","raised_again","evidence"}, and it is unclear whether text and run count as "else". I included text and run.
18. **No record of a returned finding.** Record step 2 says an unsupported finding "is returned to the reviewer as unsupported; it is not recorded". With an imported file there is no reviewer present, and the run keeps no trace that item 4 was dropped. I told the user only.
