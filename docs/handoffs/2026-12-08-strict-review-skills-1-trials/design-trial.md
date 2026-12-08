## 1. REPORT

# Review: docs/design/renewals.md (Design: loan renewals)

**Verdict:** No, not as written: the stated limits put a loan's due date at week 13 against the twelve-week goal (N1), no part stores or checks the renewal count (N2), the limit is three in one section and five in another (N3), the overdue main use has no outcome (N4), and the request as specified is rejected by the schema the document relies on (N5).

## Basis

- Mode: design
- Scope: `docs/design/renewals.md`, all sections; left out on purpose: nothing in the document. `src/`, `tests/` and `README.md` were read in full and run as evidence about the existing system; they are not under review.
- Reference point: document Version 3, dated 2026-04-02, as committed in 7e67367 (2026-12-08, the only commit; working tree clean). The existing system was compared at the same commit.
- Reviewer: did not write the work; passes ran in one context. The refutation was not independent: the context that raised each candidate also tried to refute it.
- Entry evidence: none supplied with the document. Design entry conditions: three goals, one non-goal, the decision asked for and three main uses are stated; constraints are not stated in a section of their own. Project check from `README.md`, run during this review: `python3 -m unittest discover -s tests -t .`, 2 tests, OK.
- Record: no ledger: this review started without history and leaves none.
- Passes: Scenario walk, Failure, Consistency, Consumer, Operator, Trust and data, Change, Alternatives; not run: none.
- Run: the unit tests (2, OK); `validate(RENEW_REQUEST, …)` with five request bodies; `record_return` with two bodies; text searches over the document and over `src/`, `tests/`, `README.md`. Bytecode writing was switched off; `git status` was clean afterwards.

## Findings

### N1 · high · Three renewals put the due date at week 13, past the twelve-week goal

- **Root cause:** The first loan period, the extension per renewal and the maximum number of renewals do not sum to the limit that goal 2 sets.
- **Evidence:** `A loan can be renewed at most three times. Each renewal adds three weeks. A first loan period is four weeks.` (docs/design/renewals.md § Renewal limits)
- **Evidence:** `A loan can be renewed up to five times in exceptional cases.` (docs/design/renewals.md § Renewal flow)
- **Evidence:** the goal that breaks: `No loan stays out longer than twelve weeks.` (docs/design/renewals.md § Goals, goal 2)
- **Trigger:** A borrower renews one loan three times. None of the requests is unusual.
- **Consequence:** 4 + 3 × 3 = 13 weeks. Built as written, every loan renewed to the regular limit is due one week after the limit of goal 2. A loan renewed five times is due at week 19.
- **Verified:** by arithmetic on the quoted numbers. § Renewal flow says each renewal counts from the due date (`adds three weeks to the due date`), so renewing early does not shorten the total. Searched every section for a cap on the due date or a shorter last renewal; found none. Same context.
- **A fix must:** the latest due date the limits allow is at most twelve weeks after the loan starts, for every allowed number of renewals.
- **Class:** numbers-contradict-goal

### N2 · high · No part stores the renewal count or compares it with the limit

- **Root cause:** The design states a limit on renewals and names neither the data that holds the count nor the step that refuses a renewal.
- **Evidence:** `The service adds three weeks to the due date and returns the new date.` (docs/design/renewals.md § Renewal flow). This is the whole behavior of the service; no step compares anything.
- **Evidence:** ``The loan record gains one field, `due_date`.`` (docs/design/renewals.md § Data model). No count of renewals and no start date is added.
- **Evidence:** what breaks: `A loan can be renewed at most three times.` (§ Renewal limits) and `No loan stays out longer than twelve weeks.` (§ Goals, goal 2)
- **Trigger:** A fourth `POST /renew` for the same loan.
- **Consequence:** Built as written, the fourth and every later request adds three more weeks. There is no limit, so goal 2 fails for any borrower who repeats the request.
- **Verified:** searched § Renewal limits, § Renewal flow, § Data model and § Rollout for where the count is stored or compared; found neither. Searched `src/` for `renew`: the only hit is `RENEW_REQUEST = {"loan_id": int, "times": int}` (src/api/schemas.py:4). No renew handler exists and `src/` defines no loan record. `times` comes from the caller, so it is not a stored count. Same context.
- **A fix must:** one named part holds the number of renewals of a loan and refuses a request that would pass the limit, with a stated response.
- **Class:** limit-without-owner

### N3 · medium · The renewal limit is three in one section and five in another

- **Root cause:** One rule is stated in two sections with different values, and the condition that selects the second value is not defined.
- **Evidence:** `A loan can be renewed at most three times.` (docs/design/renewals.md § Renewal limits)
- **Evidence:** `A loan can be renewed up to five times in exceptional cases.` (docs/design/renewals.md § Renewal flow)
- **Evidence:** `The desk application calls the same endpoint.` (docs/design/renewals.md § Renewal flow)
- **Trigger:** A fourth renewal is requested, at the desk (main use 2) or from the web site (main use 1).
- **Consequence:** "at most three" and "up to five" cannot both be built. The request carries only the loan identifier, so the service cannot tell an exceptional case from a regular one, nor the desk from the web site. Whoever builds it has to choose three or five for every caller.
- **Verified:** searched the document for "exceptional", "librarian", "desk", and for a field or a caller role in the request. Found only main use 2 and the quoted lines; no definition. The existing schema has no field for a caller or an exception (src/api/schemas.py:4). Same context.
- **A fix must:** one maximum per stated condition, and for each condition the part that decides it and the data it decides on.
- **Class:** contradiction-between-sections

### N4 · medium · The overdue main use has no outcome in the design

- **Root cause:** The flow describes one outcome, extend and return the new date, so a main use that needs a decision has no step.
- **Evidence:** `A borrower tries to renew a loan that is already overdue.` (docs/design/renewals.md § Main uses)
- **Evidence:** the goal at risk: `Renewals must not change how late fees are computed.` (docs/design/renewals.md § Goals, goal 3)
- **Trigger:** `POST /renew` for a loan whose due date has passed.
- **Consequence:** Built as written, the service adds three weeks to a due date in the past and returns it, as for any other loan. The document does not say whether the request is refused, nor what becomes of the days the loan is already late. Inference: if the days late are derived from `due_date` once this is built, a renewal removes them and changes the fee, which breaks goal 3. Whether they are derived that way is open (U2).
- **Verified:** searched every section for "overdue", "late", "refuse", "reject", "error", "fail". "overdue" occurs only in § Main uses and "late" only in goal 3; no refusal or error outcome is stated anywhere. No renew handler exists in `src/`. Same context.
- **A fix must:** the document states the outcome of a renewal request for an overdue loan and its effect on the days already late.
- **Class:** main-use-unanswered

### N5 · medium · Two statements about the existing system do not match the code

- **Root cause:** The document describes today's request schema and today's fee storage differently from what the code at the reference point contains.
- **Evidence:** ``The web site calls `POST /renew` with the loan identifier.`` (docs/design/renewals.md § Renewal flow) and `All inputs are validated by the request schema.` (§ Rollout), against `RENEW_REQUEST = {"loan_id": int, "times": int}` (src/api/schemas.py:4)
- **Evidence:** `Fees are stored in cents as integers, as today` (docs/design/renewals.md § Data model), against `LEDGER[body["loan_id"]] = round(fee, 2)` (src/loans/returns.py:10), `RATE = 0.5` (src/loans/fees.py:1) and ``"""Fee in currency units for a return that is `days` late."""`` (src/loans/fees.py:5)
- **Trigger:** (a) The first request built from § Renewal flow. (b) Any change that reads or writes a stored fee on the assumption of integer cents.
- **Consequence:** (a) The request is rejected with "missing field: times". The document does not say what `times` means. The schema checks presence and type only, so a negative `times` and a negative `loan_id` pass it. (b) Stored fees are floats in currency units: three days late is stored as 1.5. Inference: code written to the document's description would treat that 1.5 as cents.
- **Verified:** executed. `validate(RENEW_REQUEST, {"loan_id": 17})` raises `ValueError: missing field: times`. `{"loan_id": 17, "times": -4}` and `{"loan_id": -1, "times": 1000000000}` are accepted. `record_return({"loan_id": 17, "days_late": 3})` stores `1.5`, type `float`. Same context.
- **A fix must:** each statement about the existing system matches the code at the reference point, or the document names the change that makes it true.
- **Class:** wrong-picture-of-existing-system

## Unresolved

- **U1 · The loan record.** ``The loan record gains one field, `due_date`.`` (§ Data model). `src/` defines no loan record: the only stored data is `LEDGER`, which maps a loan identifier to a fee (src/loans/returns.py:4, :10). A search of `src/`, `tests/` and `README.md` for "record", "due" and "start" found only `record_return`. Not established: whether a loan record exists outside this repository, what `due_date` is for loans that are out at rollout, and whether the start of a loan is stored. What settles it: the definition and the storage of the loan record.
- **U2 · Whether a renewal reaches the late fee.** Today the caller supplies the days late: `RETURN_REQUEST = {"loan_id": int, "days_late": int}` (src/api/schemas.py:3) and `fee = late_fee(body["days_late"])` (src/loans/returns.py:9). The document does not mention the return path. Not established: whether the caller derives `days_late` from a due date of its own, in which case a renewed loan returned inside its extension is still charged as late; or will derive it from the new `due_date`, in which case the input of the fee computation changes, which goal 3 may forbid. What settles it: where the caller of the return request gets the due date today, and whether goal 3 covers the input `days_late` or only the function `late_fee`.

## Questions for the author

1. What does a repeated `POST /renew` for one loan do (double submission, retry after a timeout): one renewal or two? Each accepted request adds three weeks and, once a count exists, uses one of the allowed renewals.
2. Who may renew which loan, and which part identifies the caller: the gateway or the service? The request carries only an integer loan identifier, and main use 2 has a librarian act for a borrower. The document states no requirement here, so this is a question and not a finding.
3. Does goal 2 limit the due date, or the time until the loan is actually returned? Under the second reading an overdue loan close to week twelve must be refused, whatever N4 decides.
4. What does the service answer when it does not renew (unknown loan identifier, loan already returned, limit reached, overdue), and in which format is "the new date"? The web site and the desk application both have to be written against these answers.
5. How is the endpoint turned off after it has run, and do due dates that were already extended stay extended? § Rollout states the deployment only.

## Sensitivity points

- One endpoint for the web site and the desk application (§ Renewal flow) depends on the assumption that both callers follow the same rules. The five-times exception (N3) contradicts that assumption.
- Meeting goal 2 through a count of renewals depends on the assumption that every loan starts with four weeks and every renewal adds exactly three. A different first period for one kind of loan makes the same count break the goal.
- `renewals need no change to fee storage` (§ Data model) depends on the assumption that a renewal never writes a fee. It holds for the flow as written, and stops holding if the answer to N4 is to charge the days already late at the renewal.

## Non-risks

- Extending from the due date and not from the day of the request (§ Renewal flow): the due date after n renewals is the same whenever the borrower renews, so a count bounds the due date for loans that are not overdue.
- Rejecting renewal by e-mail (§ Alternatives): the stated reason, manual processing of each request by staff, depends on no other statement in the document, and no finding above changes it.

## Raised and refuted

- "Renewing early changes the total loan time, so a count does not bound the due date": refuted by `The service adds three weeks to the due date` (§ Renewal flow). The extension counts from the due date, not from the day of the request.
- "Renewals need a change to fee storage, because the premise 'cents as integers' is false (N5)": refuted for the flow as written. The flow writes only the due date, and `LEDGER` is written only in `record_return` (src/loans/returns.py:10). The conclusion holds; the reason given for it does not.

## Not examined

- The API gateway, the web site and the desk application: not in the repository. `The endpoint is deployed behind the existing API gateway` was compared with nothing, and whether the gateway identifies callers is not known.
- The loan record and its storage: not in the repository (U1).
- Versions 1 and 2 of the document: the repository holds only Version 3, in one commit. What changed between versions was not seen.
- Load, growth of data and behavior at a limit: the document gives no volumes and names no dependency other than the gateway, so the Failure and Operator passes had nothing to check these against.
- How someone learns that the endpoint works or is broken: the document is silent and states no requirement; not raised as a finding.

## Outside the scope

- `src/api/schemas.py:7-13`: `validate` checks presence and type only for `RETURN_REQUEST` as well, and accepts fields the schema does not list. Same shape as N5 (a). Not investigated.
- `src/loans/fees.py:8` and `src/loans/returns.py:10`: money is computed as a float and rounded when stored. Seen while checking N5 (b). Not investigated.

---

## 2. FRICTION LOG

**Where the steps ran.** Every step ran in my own context; no subagents. My host has no subagent tool. Its only way to get another context is a tool that starts a whole new remote session, which would not see the local project directory. I judged that out of proportion, followed "Without separate contexts", and stated in the report that the refutation was not independent. Steps 5 and 10 were skipped as instructed (no ledger). Step 8 had nothing to act on. `sources.md` and `code-passes.md` were not read, as the skill directs.

1. **"Separate contexts available" is undefined.** Step 1 has me record whether separate contexts are available but gives no test for it. It does not say how far to go to get one (subagent tool only? a new remote session with the files pasted in?) or what the minimum hand-over is. I had to decide myself.

2. **Independent passes are impossible in one context, and the fallback does not admit it.** Step 4 requires each pass to run "without the other passes' results". "Without separate contexts" only fixes the order of steps 4, 5 and 7. By the time I ran Consumer I already knew about the `times` field from Consistency. The skill should say that pass independence is lost too, and the template should carry that, not only "the refutation was not independent".

3. **The Failure pass premortem cannot be done as written.** It says "Before rereading the document, write the most likely reasons". Step 1 (design entry conditions) and step 2 ("Read every line in scope") had already made me read the whole document twice in the same context. The premortem was fully contaminated. The pass order relative to steps 1 and 2 only works with a fresh context that received just the purpose statement.

4. **Step 1 says "Record before reading anything in depth", but design mode needs the document read first.** The entry conditions (goals, constraints, decision, main uses) and the reference point (version and date) all come from inside the document. For a 45-line document, finding them is reading it.

5. **"Entry evidence" has no design-mode meaning.** Step 1 defines it as checks run with output and known gaps, and tells code mode to run the project's checks. Design mode gets no instruction. The template line `Entry evidence: <checks the author supplied, or checks run at entry, with results>` has no wording for a design. I composed "entry conditions stated / not stated" myself, and ran the README's test command unasked because the Consistency pass relies on the code.

6. **A missing Constraints section has no rule.** design-passes lists four entry conditions, but the stop rule covers only goals and main uses. The document has no constraints. "Find in the document, or ask for" does not say whether to block on asking, proceed, or record. I could not ask (I run as a subagent), so I proceeded and noted it in Basis.

7. **"Do not give it the author's description" is meaningless in design mode.** The document under review is the author's description, goals and rationale included. Step 2's claims list ("the description, commit messages, comments, the rationale section") is the scope itself. Nothing could be withheld from the passes.

8. **The step 2 outputs go nowhere.** I wrote the three-to-six-line purpose statement and the list of author claims. The template has no place for either. In one context they are working notes that nobody sees. In design mode the purpose statement also duplicates the entry conditions.

9. **"Expensive to reverse" has no criterion.** "Run Change and Alternatives for any decision that is expensive to reverse" made me guess. I decided that an endpoint shared by two clients plus a stored field qualifies. The rule also ignores the obvious case that the document has its own Alternatives section.

10. **No scaling for a small document.** All eight passes ran on 45 lines. The 3-versus-5 contradiction was found by Scenario walk, Consistency, Consumer and Trust and data; the missing count by three passes. The skill has a rule for a scope that is too large and none for one where eight passes are overkill. This felt wasteful.

11. **Four of the eight passes can barely produce a finding under the evidence rule.** "A candidate that cannot name what it breaks is not a finding", and what it breaks must be quoted from the document or stated by the user. This document has three goals. Almost everything from Operator, Change, Alternatives and Trust and data (no rollback, no idempotency, no authorization, no monitoring, no "leave it as it is" alternative) breaks no quoted goal. The skill does not say what happens to such a candidate: dropped silently, turned into a question, or listed as refuted. I turned those whose answer changes the build into questions and dropped the rest (monitoring went to "Not examined"; the missing "leave it as it is" alternative is nowhere in the report). The Alternatives pass explicitly asks whether "leave it as it is" is among the alternatives, yet the answer "no" has no home in the template.

12. **Three states versus the design outputs.** Step 7 and the exit criteria say every candidate ends as confirmed, rejected or unresolved. Design mode adds "question for the author" as a de facto fourth state. The exit criteria do not mention it.

13. **The line between Unresolved and Question is fuzzy.** U2 (does the renewed due date reach `days_late`?) rests on an unknown fact about the existing system and on the unstated meaning of goal 3. The first makes it Unresolved, the second makes it a Question. I guessed Unresolved.

14. **The finding block in the template does not match the design evidence form.** design-passes requires Quote and location, Condition, What it breaks, Consequence, and its example uses fields "Absent", "Condition", "Breaks". The template has Root cause, Evidence, Trigger, Consequence, Verified, A fix must, Class. There is no "Breaks" field and no "Absent" field. I mapped Condition to Trigger, put the broken goal in as an extra Evidence line, and put the absence search under Verified. Another reviewer would map it differently, so reports will not be comparable.

15. **"The absence of a disproof is not a confirmation" sits badly with findings about something missing.** N2 and N4 are confirmed by a documented search that found nothing. design-passes allows that as evidence ("For something missing: which sections were searched, and for what"). Step 7 can be read as forbidding it. I treated a recorded absence search as positive evidence. The skill should say so explicitly.

16. **"Class: <defect class key>" has no vocabulary without a ledger.** The only key anywhere is the example's `limit-without-owner`. I invented four more. Nothing consumes them, and they may clash with a ledger set up later. The template should say to omit Class when there is no ledger, or list the keys.

17. **The severity table is written for code.** "On a path that is reachable" and "Correct today; costly later" needed reinterpreting for a design that is not built. I read "reachable" as "occurs in a stated main use or the normal flow". Two cases have no rule: a contradiction where the consequence is "the builder must guess" and not wrong results (N3), and a finding whose consequence depends on an unresolved item (N4 depends on U2). I could not derive high versus medium for N4 from the table; medium is a judgment.

18. **A confirmed finding with a conditional consequence.** The wording rules say "No hedging words in place of a verification state" and "State an inference as an inference". N4's worst consequence holds only if U2 resolves one way. The template does not say whether a confirmed finding may point at an unresolved item for part of its consequence. I did it and labelled it an inference.

19. **Three different granularity rules.** Step 6 wants the root cause as a mechanism. Step 8 says two reports are the same finding "when one reasonable fix would remove both". The template says "One finding per root cause". How abstractly the root cause is worded decides the count. Under the template rule I merged the `times` mismatch and the fee-storage statement into N5 ("describes the existing system wrongly"), although they have different fixes and different consequences, so step 8's test would split them. I kept N2 and N4 apart although "the flow has only a success outcome" could merge them. Both choices are arbitrary. A merged block also has a single Trigger, Consequence and severity for two defects; I had to write "(a)/(b)" inside the fields.

20. **The sibling sweep is worded for code.** "Start from the exact shape, then generalize one element at a time. Stop generalizing when more than half of the hits are noise" means nothing in a 45-line document. The design version ("looked for in the others of the same kind") found no others, because there is one flow and one interface. The step also says "Record the searches that were tried, including the ones that failed", and the template has no place for that record. I folded the searches into the Verified lines.

21. **The status of the existing system is undefined in design mode.** The Consistency pass and the refute step require opening and searching the code. Step 1 forces a choice between "paths in scope" and "left out on purpose". I invented a third category, "read as evidence, not under review". It follows that step 6's "siblings outside the scope are listed, not investigated" applies to code defects I had already run and confirmed (the schema checks types only; money is a float). I listed them under "Outside the scope" as "not investigated", which is only half true.

22. **"Pre-existing findings" and "the change" have no design-mode meaning.** Step 9 says the report "lists pre-existing findings apart from those the change introduced", and the template defines them as "present before the change". A design review has no change and no base. Defects in the existing code that the design builds on have no proper section.

23. **Step 3 lists the wrong set of steps to skip.** Without a ledger it says to skip steps 5 and 10. Step 8 also has nothing to do and is not listed. "Read both from the base branch and not from the change under review" does not apply to a design in a single-commit repository.

24. **Small mismatch on the Record line.** Step 3 says the report must state that the review "started without history and leaves none". The template's Record line says only "no ledger: this review started without history". I added "and leaves none".

25. **Reference point for a document.** The skill asks for "the version and date of the document". The document says 2026-04-02; the only commit is 2026-12-08. The skill does not say to note such a gap. It also does not ask for the commit of the existing system the design was compared with, although N5 depends entirely on it. I recorded both.

26. **"Changes no tracked file" is too weak.** Running Python in the project writes `__pycache__` into a tree with no `.gitignore`. Those are untracked files, so the rule allows them, but they dirty the project. I switched bytecode writing off on my own initiative. The rule should read "leaves the working tree as it was".

27. **The Consumer pass says "Count the concepts and steps the consumer needs".** I counted (one request; two concepts, three with the undocumented `times`). The count has no threshold and no place in the report.

28. **Non-risks have no evidence standard.** Findings need four evidence items; a non-risk needs "one line each with the reason". In a document where most decisions do not hold up, I felt pressure to fill the section, and the two I list were examined far less rigorously than any finding. This is the mirror image of "never add a finding to look thorough", and nothing guards against it.

29. **Step 2 offers two options for a part that cannot be understood: ask the author or list it under "not examined".** "Exceptional cases" and the meaning of `times` could not be understood. I made them part of findings N3 and N5, a third option the step does not name.

30. **The verdict must be one sentence.** With five blocking findings the sentence gets long. The template also does not say which severities count as blocking. I treated all five as blocking for the question "can we build it as written", because each one forces the builder to guess or to contradict the document.

31. **Candidates get written out several times.** Step 4 says each pass "returns candidates in the evidence form of its mode". In one context that means writing each candidate in full per pass, then again at step 6 (root cause), step 7 (state) and step 9 (finding block). I kept the pass candidates as short notes and wrote the full form once, at step 9. That is a deviation from the letter of step 4.

32. **The worked example hands over a finding of this trial.** The example in `design-passes.md` is a loans design, § Renewal limits, a renewal limit nobody enforces, and goal 2 "No loan stays out longer than twelve weeks", class `limit-without-owner`. That is N2 of this review, nearly word for word, and I had read it at step 1 before any pass. This trial cannot show that the method finds N2 unaided. In real use the example will anchor reviewers toward that defect class.