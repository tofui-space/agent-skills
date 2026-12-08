# Design trial 2

Fixture: a one-page design for retrying webhook deliveries, with a small event store in the repository read as evidence.
Not described by any example in the skills.

**Score:** all five seeded defects found:
- the give-up point (10 doubling attempts, 8 h 31 min) meets neither the 3-day goal nor the 6-hour goal (N1, with question Q1 on which goal governs);
- queued ids can resolve to another event, because the store reuses ids after a purge (N2, shown by running a scratch copy);
- send order by due time and eight parallel workers break per-endpoint order (N3 and N4, two mechanisms);
- a timeout retry with nothing to recognise a repeat breaks exactly-once (N5, with the worker-stop case as N8);
- the design assumes 30-day retention where the store keeps 7, so a 14-day pause loses payloads (N6).

Seeded gaps found: rollback and switch-over (G-2), a way to know it works (G-3). The pause ambiguity was found (N7).
Decoys handled: the rejected fixed-wait alternative and the single-endpoint non-goal were listed as non-risks with evidence; a load-storm candidate was refuted.
No false positive.

**Fixed after this trial** (in strict-review SKILL.md, design-passes.md, report-template.md):
- 1: a constraint stated inside a goal or non-goal counts as stated.
- 2: same as code trial item 1.
- 3: Change and Alternatives have separate triggers; on a small document the cap of two wins.
- 4: the Failure list is written from the title, the decision, the goals and the main uses.
- 5: step 1 reads the header too; a missing entry section is looked for in the headings only.
- 6: the anchor is where the mechanism is stated; a section that only relies on it goes in "Siblings searched" (also in the ledger README rule 2).
- 7: one mechanism that breaks two goals is one finding with two Breaks lines, plus a question when the goals conflict.
- 8: an ambiguity is confirmed when one reading breaks a stated goal or main use.
- 9: the part of a missing piece that a goal requires is a finding; the rest is a gap.
- 10: a consequence that depends on an absent part of the existing system takes the design's statement as given and opens an unresolved item.
- 11: the existing system may be run in a scratch copy.
- 12: in design mode the base branch is the one the document will be merged into.
- 13: design mode does not stop to ask; an unmade decision becomes a question.
- 14: the verdict answers an approve or merge question first.
- 15: an assumption already false is a finding, not a sensitivity point.

**Declined:**
- 16: repeated passes on a small document in one context. The five passes took about 2.5 of 8.5 minutes, and N3 and N4 came from them.

The trial agent's full output follows.

---

Contexts: I ran everything in one context. No available tool starts a fresh agent that can read these local files. The cloud-session tool starts an agent in its own container, which cannot see the scratchpad. I followed the skill's section "Without separate contexts". Scratch files are in `/tmp/claude-0/s/075146539962/scratchpad/trials2/design/work/` (`01-entry.md`, `02-failure-list.md`, `03-understand.md`, `04-passes.md`, `06-07-sweep-refute.md`, `probe_store.py`, `copy/`, `10-report.md`).

# 1. REPORT

# Review: docs/design/webhook-retries.md

**Verdict:** Not ready to approve: N1, N2, N3, N4 and N5 are high and block; N6, N7 and N8 are medium and do not block on their own.

## Basis

- Mode: design
- Scope: `docs/design/webhook-retries.md`; left out on purpose: none; read as evidence: `src/events/store.py`, `src/events/endpoints.py`, `tests/test_store.py`, `README.md`
- Reference point: document "Version 2, 2026-05-04"; read at commit `0076f4c` (main, committed 2026-05-04, which agrees with the document date); existing system compared at the same commit `0076f4c`
- Reviewer: did not write the work
- Contexts: one: neither the passes nor the refutation were independent, and the passes saw the author's description (the document itself). The Failure pass's list was written after reading only the header, Goals, Non-goals and Main uses.
- Entry evidence: goals, non-goals, the decision asked for ("approve the retry schedule and the worker model below") and four main uses are stated. Constraints are not stated as such; limits appear only inside the goals (3 days, 6 hours) and as a non-goal (payload format unchanged). Entry evidence: absent (constraints).
- Claims checked:
  - "The event store keeps events for 30 days" (§ Payloads): did not hold; the store keeps 7 days (N6).
  - "which covers every retry" (§ Payloads): holds for the retry span (8 h 31 min), not for a pause of more than 7 days (N6).
  - "the queue holds only event identifiers" (§ Payloads), which assumes that an id names one event: did not hold (N2).
  - That the schedule and worker model meet Goals 1 to 4 (header): did not hold for Goal 1 and Goal 2 (N1), Goal 3 (N3, N4) or Goal 4 (N5, N8, N2).
  - "A fixed wait of 5 minutes ... keeps hammering an endpoint that is down" (§ Alternatives): held (see Non-risks).
  - "Today the service sends each event ... once" (§ Background) and "the current one-shot sender" (§ Rollout): not checked, because no sender code is in the repository.
  - "customers asked for push delivery, and polling would add load on our side" (§ Alternatives): not checked; no data in the repository.
- Record: no ledger (searched the project for `**/review-ledger/findings.jsonl`: none). This review started without history and leaves none.
- Passes: scenario-walk, failure, consistency, operator, alternatives, then sweep and refute. Not run: consumer, change and trust-and-data, because the document is about one page (small scope).
- Run: a scratch copy of `src/` was probed with Python bytecode switched off (`work/probe_store.py`). Results: after an 8-day pause, `get(id)` returns `None`. After a purge, a new event received the id of a still-stored event, and `get` returned the older event. The retry span is 511 min for 10 attempts and 1023 min for 11. The project's working tree was not changed.

## Findings

### N1 · high · The give-up point meets neither the 3-day goal nor the 6-hour goal

- **Root cause:** Delivery is given up after a fixed count of ten doubling attempts. That count spans 511 minutes (8 h 31 min), and the span is not derived from either time goal.
- **Evidence:** `The wait before attempt n+1 is 2^(n-1) minutes: 1, 2, 4, 8 and so on. After the tenth failed attempt the delivery is given up` (docs/design/webhook-retries.md § Retry schedule). The waits before attempts 2 to 10 add up to 1+2+...+256 = 511 min. If "tenth failed attempt" means ten retries after the first attempt, the span is 1023 min (17 h 3 min), and the result is the same.
- **Condition:** Main use 2, an endpoint "down for two days during a migration". Separately, any delivery that cannot succeed.
- **Breaks:** `A customer never loses an event because its endpoint was down for less than three days.` (§ Goals 1). Also `A delivery that cannot succeed is given up and reported to the customer within 6 hours of the event.` (§ Goals 2)
- **Consequence:** Built as written, every event from the first 39 h 29 min of a two-day outage is given up before the endpoint recovers, and it never reaches the endpoint. Even if the e-mail "lists the failed events" with their content, the customer is back to the hand rebuild that § Background names as the problem. A delivery that cannot succeed is reported after 8 h 31 min, not within 6 h.
- **Verified:** Arithmetic on the quoted schedule, in the same context. Searches for `replay|redeliver|resend|redrive|manual|API` found no path that delivers a given-up event; the only hit was the rejected polling alternative.
- **Siblings searched:** `day|hour|minute|second`. The other time limits are 14 days (§ Customer settings), 30 days (§ Payloads) and 10 s (§ Retry schedule). None is a second give-up point, and the design has one retry schedule.
- **A fix must:** Put give-up and report at points that satisfy Goals 1 and 2 together, once Q1 settles how the two goals relate.

### N2 · high · Queued event ids can resolve to a different event

- **Root cause:** Every queued attempt is keyed only by an event id. The existing store assigns ids as `len(EVENTS) + 1`, so ids repeat once `purge()` has removed events, and `get()` returns the first match.
- **Evidence:** `Payloads are read from the event store when an attempt is sent, so the queue holds only event identifiers.` (docs/design/webhook-retries.md § Payloads). Store: `"id": len(EVENTS) + 1,` (src/events/store.py:10). `get()` returns the first event whose id matches (src/events/store.py:20-24).
- **Condition:** Any event appended after a purge has removed older events. Purge is the store's expiry mechanism, and § Payloads states that the store expires events.
- **Breaks:** `Each event reaches the endpoint exactly once.` (§ Goals 4). Also `A customer never loses an event because its endpoint was down for less than three days.` (§ Goals 1)
- **Consequence:** Probe on a scratch copy: after a purge removed one event, a new event for customer c3 received id 2, which is the id of customer c2's event still waiting for a retry, and `get(2)` returns c2's event. The queue holds only ids, so a worker takes the destination from the event it reads. c2 therefore receives its event again, and c3's event is never sent. If a build stores the endpoint beside the id instead, c2's payload goes to c3's endpoint; that is an inference, because the design makes neither choice. Every consequence depends on `purge()` running in production, which is not established here (U2).
- **Verified:** By running a scratch copy of `src/events/store.py`, in the same context.
- **Siblings searched:** § Workers ("A worker reads the payload from the event store") is the same lookup step, not a second mechanism. § Retry schedule's e-mail "lists the failed events": if it lists them by id, it lists the wrong event (same mechanism). A search for `identifier|\bid\b|ids` found nothing outside § Payloads.
- **A fix must:** Make a queued reference identify exactly one event for as long as any attempt for it can still run.

### N3 · high · Due-time order lets newer events overtake older retried ones

- **Root cause:** Send order is each delivery's own due time, so a newer event's first attempt comes due before an older event's pending retry for the same endpoint.
- **Evidence:** `Due attempts are kept in one queue, ordered by the time they are due.` (docs/design/webhook-retries.md § Workers)
- **Condition:** Main use 1. The endpoint errors from t=0 to t=20 min. Event E1 at t=0 is attempted at 0, 1, 3, 7 and 15 min and succeeds at 31 min. Event E3 at t=21 min succeeds at its first attempt at 21 min.
- **Breaks:** `Events for one endpoint arrive in the order in which they occurred.` (§ Goals 3)
- **Consequence:** Built as written, E3 arrives before E1 in the main use the design names first. Any error spell reorders the events that occurred during it against the events after it.
- **Verified:** By walking main use 1 through the quoted rules, in the same context. A search for `order|hold|block|wait` found no rule that holds later events of an endpoint while an earlier one is pending.
- **Siblings searched:** The resume in § Customer settings decides no order of its own and inherits this one. The switch-over in § Rollout states no order (see G-2). The design has one queue.
- **A fix must:** Deliver an endpoint's events in occurrence order across retries.

### N4 · high · Parallel workers send one endpoint's events concurrently

- **Root cause:** Nothing limits an endpoint to one attempt in flight, so the eight workers can send events of one endpoint at the same time. This is a second mechanism in the section of N3.
- **Evidence:** `Eight workers take the next due attempt from the queue; any free worker can take any attempt.` (docs/design/webhook-retries.md § Workers)
- **Condition:** Main use 3. On resume, `every waiting event is sent` (§ Customer settings), so all waiting events are due at once. It also happens whenever two events of one endpoint come due within one send time.
- **Breaks:** `Events for one endpoint arrive in the order in which they occurred.` (§ Goals 3)
- **Consequence:** Built as written, up to eight events of one endpoint are in flight together and arrive in whatever order the network and endpoint give them. Each one that fails then enters its own retry clock, which reorders them further (N3).
- **Verified:** By reading, in the same context. A search for `lease|lock|claim` found nothing.
- **Siblings searched:** The design has one worker pool. The resume in § Customer settings is the condition where this peaks, not a separate mechanism.
- **A fix must:** Keep at most one event of an endpoint in flight whenever order is required.

### N5 · high · A late answer causes a second delivery

- **Root cause:** An attempt without a recorded success is sent again, and the receiver is given nothing to recognise a repeat, so exactly-once depends on the sender knowing an outcome it cannot know.
- **Evidence:** `An attempt that fails, or gets no answer within 10 seconds, is retried.` (docs/design/webhook-retries.md § Retry schedule)
- **Condition:** Main use 4, "A slow endpoint takes longer than the timeout to answer". The endpoint processes the event and answers after 10 s.
- **Breaks:** `Each event reaches the endpoint exactly once.` (§ Goals 4)
- **Consequence:** Built as written, the event arrives again one minute later. An endpoint that is always slow receives it ten times, and the customer is then e-mailed that it failed.
- **Verified:** By walking main use 4, in the same context. A search for `once|twice|duplicate|idempot|dedup|again` found only § Background and § Goals 4. § Non-goals keeps the payload format, the store holds `id` outside `payload` (src/events/store.py:9-15), and no header is named.
- **Siblings searched:** § Workers covers a worker that stops between sending and recording; it is a separate anchor and finding (N8). § Customer settings does not say what happens to an attempt in flight when a pause starts. § Rollout does not say what happens to attempts in flight at the switch-over (G-2).
- **A fix must:** Make Goal 4 achievable under an unknown outcome. Either the receiver can recognise a repeat, or the goal is restated to what a sender can guarantee.

### N6 · medium · Payload retention is 7 days, not 30, so long pauses lose events

- **Root cause:** The design sizes payload lifetime on a 30-day retention that the existing store does not have.
- **Evidence:** `The event store keeps events for 30 days, which covers every retry.` (docs/design/webhook-retries.md § Payloads). Store: `RETENTION = timedelta(days=7)` (src/events/store.py:3). `purge()` keeps only events younger than RETENTION (src/events/store.py:27-29). `tests/test_store.py:15-19` asserts that an 8-day-old event is removed.
- **Condition:** Main use 3 with a pause of more than 7 days, which the design allows: `A customer can pause deliveries for up to 14 days.` (§ Customer settings)
- **Breaks:** `on resume, every waiting event is sent.` (§ Customer settings). Also main use 3, `A customer pauses deliveries for maintenance and resumes them.` (§ Main uses)
- **Consequence:** Built as written, events older than 7 days have no payload at resume. The probe shows `get(id)` returning `None` after an 8-day pause. With N2, the id may instead resolve to another event. This depends on `purge()` running (U2).
- **Verified:** By reading the store and its test, and by running a scratch copy, in the same context.
- **Siblings searched:** The other spans that rely on store lifetime are the retry span (8 h 31 min) and Goal 1's 3 days, and both fit within 7 days. Only the pause does not. No section copies payloads during a pause.
- **A fix must:** Keep every payload for at least the longest pause plus the retry span.

### N7 · medium · How paused attempts "wait" in a due-time queue has three readings

- **Root cause:** The workers take attempts from the head of a due-time queue, and the design states no way to hold one customer's due attempts while other customers' attempts proceed.
- **Evidence:** `While paused, attempts are not sent and wait in the queue` (docs/design/webhook-retries.md § Customer settings), against `Eight workers take the next due attempt from the queue` (§ Workers).
- **Condition:** Main use 3. A paused customer's attempt comes due.
- **Breaks:** Main use 3, `A customer pauses deliveries for maintenance and resumes them.` (§ Main uses), together with the other customers' deliveries that share the queue.
- **Consequence:** Built as written, the builder must choose between three readings with different results. (a) Skip paused entries in place, which needs a queue searchable by customer that § Workers does not describe. (b) Take the attempt and put it back; with its old due time it is at the head again, so the workers loop on it and other customers wait. (c) Count it as a failed attempt; ten such attempts take 8 h 31 min, so a 14-day pause ends in give-up. The design also does not say whether the retry count restarts on resume.
- **Verified:** By reading, in the same context. `src/events/endpoints.py:6` has a per-endpoint `"paused"` flag and nothing in a queue.
- **Siblings searched:** The design has one paused state.
- **A fix must:** State how a due attempt of a paused customer is held without blocking or consuming other attempts, and what its retry count is on resume.

### N8 · medium · A worker that stops between sending and recording loses or repeats the attempt

- **Root cause:** The step at which an attempt leaves the queue is not stated, so a worker that stops after sending and before recording either loses the attempt or sends it again. This is the same class as N5, at a different step.
- **Evidence:** `A worker reads the payload from the event store, sends it, and records the result.` (docs/design/webhook-retries.md § Workers). A search for `lease|lock|claim|visib|remove|take` found only "take the next due attempt".
- **Condition:** A worker process stops (a crash, or the restart of a release) after the request is sent and before the result is recorded.
- **Breaks:** `Each event reaches the endpoint exactly once.` (§ Goals 4) if the attempt is removed after recording. `A customer never loses an event ...` (§ Goals 1) if it is removed on take.
- **Consequence:** Built as written, either reading breaks one of the two goals for the attempts in flight when a worker stops, which is up to eight per stop.
- **Verified:** By reading, in the same context.
- **Siblings searched:** The design describes no other worker step.
- **A fix must:** State when an attempt leaves the queue, so that a stopped worker's attempt is neither lost nor resent beyond what Goal 4, as settled by N5, allows.

## Unresolved

- **U1** Where the customer's e-mail address comes from (§ Retry schedule, "the customer gets an e-mail"). `src/events/endpoints.py:6` stores url, secret and paused, and a search for `mail` over the repository found nothing. To settle it, name the source of the address; customer records may live outside this repository.
- **U2** Whether and where `purge()` runs in production. No caller is in the repository. The consequences of N2 and N6 depend on it. To settle it, find the scheduler or service entry point that calls `purge()`.

## Questions for the author

- **Q1** For an outage between 6 hours and 3 days, which governs: Goal 1 (no loss) or Goal 2 (give up and report within 6 h)? Does "given up" leave the event deliverable later, for example by replay? This matters because, as written, the two goals cannot both hold for such an outage, and N1's fix depends on the answer.
- **Q2** Which answers count as a failed attempt, and which end the delivery at once (4xx, 410 Gone, redirects)? This matters because a 4xx during the migration in main use 2 is either retried, which keeps Goal 1, or ends the delivery, which breaks it. A permanent 400 retried for hours also delays Goal 2's report.
- **Q3** What event volume and what share of slow endpoints are expected, and may one customer's slow endpoint delay other customers' deliveries? This matters because each attempt to a slow endpoint holds one of eight workers for up to 10 s, which allows at most 0.8 such attempts per second across all customers. The design states no per-endpoint limit and no queue limit.
- **Q4** What happens when a pause reaches 14 days: automatic resume and send, or give-up? This matters because the two answers send or drop up to 14 days of events.

## Gaps

- **G-1** Failure behaviour of our own dependencies: the event store, the outbound network and the e-mail sender. Searched every section for `store`, `fail`, `e-mail|email|report` and `limit|capacity|load|volume|rate|backlog|size`, and found nothing. Goal 1 covers only the customer's endpoint. This leaves open whether a store or network outage on our side counts as failed attempts, in which case an outage longer than 8 h 31 min gives up every delivery in flight. It also leaves open what happens to the Goal 2 report when the e-mail cannot be sent, since e-mail is the only report path named.
- **G-2** Rollback and switch-over. Searched every section for `rollback|roll back|revert|turn off|switch|flag`, and found nothing. § Rollout is the single sentence "The retry service replaces the current one-shot sender in one release." This leaves open how the service is turned off after it has run, what happens to the attempts queued at that point, and how events that occur during the switch are sent once and in order.
- **G-3** A way to know it works or is broken. Searched every section for `metric|alert|monitor|dashboard|log|know`, and found nothing. Nothing shows queue depth, the give-up rate or the attempt failure rate; the only signal is the e-mail to the customer.
- **G-4** Alternatives for the worker model. § Alternatives lists "Customers poll an events API" and "A fixed wait of 5 minutes between attempts". Neither concerns the worker model, which is half of the decision asked for in the header. One queue per endpoint, for example, is not discussed, although it bears on N3, N4 and Q3.

## Sensitivity points

- § Payloads, reading payloads at send time: this holds only while store retention is at least the longest pause plus the retry span. It is already false (N6). It flips again if the schedule is stretched toward 3 days for Goal 1, or if the pause limit or the retention changes.
- § Workers, "Eight workers": this is enough only while few endpoints answer slowly, because each slow attempt holds a worker for 10 s (Q3).
- § Alternatives, polling rejected because it "would add load on our side": the chosen design reads the payload from the store on every attempt, up to ten per event. The rejection flips if those reads cost more than polls would. The document gives no figures, and this review did not check either side.

## Non-risks

- `A fixed wait of 5 minutes between attempts. Rejected: it keeps hammering an endpoint that is down.` (§ Alternatives). Checked: over the same 8 h 31 min, a fixed 5-minute wait makes about 102 attempts against 10 for the doubling schedule. The objection to the shape of the schedule holds; N1 concerns where it stops.
- `Deliveries to more than one endpoint per customer.` (§ Non-goals). Checked against `"""A customer has at most one endpoint."""` (src/events/endpoints.py:5). The design's single-endpoint assumption matches the existing system.

## Raised and refuted

- Aligned retries cause a load storm: refuted by `Eight workers take the next due attempt` (§ Workers), which caps concurrent sends at eight, and by due times that are offset by each event's own occurrence time (§ Retry schedule). Concurrency at one endpoint is N4.
- "Leave it as it is" is missing from § Alternatives: refuted by § Background, which states its cost: `When the endpoint is down or slow, the event is lost, and customers rebuild their state by hand.`
- The queue needs a due time and an attempt count but "holds only event identifiers": refuted by `ordered by the time they are due` and `records the result` (§ Workers). In context, "only" contrasts the identifiers with payloads.

## Not examined

- The one-shot sender described in § Background and § Rollout. It is not in the repository, so its behaviour and the claims about it were not checked.
- Customer records and e-mail sending. They are not in the repository (U1).
- Whether production uses the event store as it is in the repository, an in-process list. Findings N2 and N6 assume that it does.
- Every line of the document in scope was read.

## Outside the scope

- `src/events/store.py:10` reuses ids after `purge()`. This is a defect of the existing store in its own right, run in a scratch copy. It enters this review only through N2.
- `src/events/store.py:20-24` `get()` scans every event linearly. Only seen; not measured.

Questions I would have asked the user (I could not ask, so I made the choice shown):
- Is the existing store in the repository the production store, and does `purge()` run? I assumed yes, because § Payloads says the store expires events.
- Should mediums block approval? I followed the default: they do not.

# 2. FRICTION LOG

1. **"Constraints" with no section of their own.** design-passes.md says: "For the record: `present` when all four are stated, `absent` when some are missing." It defines constraints as "what it may not change, and the limits it must stay within". The document has no constraints section, but it does have limits inside its goals (3 days, 6 hours) and a non-goal that works as a constraint (payload format). The skill does not say whether constraints implied this way count as stated. I recorded `absent` and continued.

2. **What counts as a separate context.** SKILL.md step 1 says: "whether separate contexts are available: a tool that starts a fresh agent which can read the files in scope." I had a tool that starts a fresh cloud agent, but that agent cannot read local scratch paths. The skill does not say whether pasting the document text into that agent's prompt counts. I chose one context.

3. **The small-document rule conflicts with the Change and Alternatives rule.** design-passes.md says: "Run Change and Alternatives when a decision is expensive to reverse ..., or when the document has its own section on alternatives." It also says: "When the document is under about five pages, run the three passes above and at most two others." This document has an Alternatives section, so that rule requires both Change and Alternatives, and Operator clearly applies too. That is three optional passes against a cap of two. It is also unclear whether an alternatives section is meant to trigger Change as well as Alternatives. I ran Operator and Alternatives, and recorded Change as not run for "small scope".

4. **The Failure list needs a purpose statement before one exists.** design-passes.md says: "With separate contexts, give this pass only the purpose statement, the goals and the main uses". SKILL.md says: "In design mode, write the Failure pass's list right after step 1, before step 2 reads the document in full." The purpose statement is written at step 2, after the full read, so it cannot exist yet. I used the title, the goals, the main uses and the decision line instead.

5. **Which sections step 1 allows me to read.** SKILL.md step 1 says: "in design mode, read only the sections that state goals, constraints, the decision and the main uses". The decision sat in an untitled header line, constraints had no section, and § Background does not fit any of the categories. It is unclear whether I should scan other sections to find constraints. I read the header line, Goals, Non-goals and Main uses, and left Background for step 2.

6. **One mechanism described in two sections.** design-passes.md says: "The same mechanism in two sections is two findings of the same class". report-template.md says: "The same mechanism at another anchor is its own finding; its root cause names the first one." N2's id-only queue is stated in § Payloads and used in § Workers. N3 and N4 reach their peak at the resume in § Customer settings. Read literally, these rules turn one defect into two or three findings. The rules do not separate "the mechanism recurs in another section" from "one mechanism is described across sections". I kept one finding at the section that states the mechanism, and listed the other sections under "Siblings searched".

7. **One parameter that breaks two goals in opposite directions.** design-passes.md says: "One finding is one mechanism at one anchor". The 10-attempt cap gives up too early for Goal 1 and too late for Goal 2. It is unclear whether that is one mechanism or two. I merged it into N1 with two Breaks lines, plus question Q1.

8. **Ambiguity as a finding versus a question.** The severity table rates as medium a case where "two readings of the document give different results, so the builder must guess". The Confirmed end state, however, requires that "It breaks a stated goal, requirement or constraint", and a Question is a case where "It turns on a requirement nobody stated". An ambiguity breaks no goal by itself, so it is unclear what goes on the "Breaks:" line. The skill also does not say how a document that is ambiguous differs from one that is silent. I made ambiguous text a medium finding (N7, with Breaks set to main use 3), and made silence a question (Q2, which answers count as failures).

9. **Gaps that a goal partly requires.** design-passes.md says a gap is a missing part where "no stated goal requires it". When the e-mail cannot be sent, Goal 2 (report within 6 h) partly requires that behaviour, while the store and network outages are covered by no goal. I filed all of it as gap G-1, with a note.

10. **The existing system is only partly in the repository.** design-passes.md says: "The code or documents a design describes are read as evidence". It gives no guidance for an existing system that is only partly in the repository: here there is no sender and no caller of `purge()`, and that affects whether N2 and N6 can be reached. Together with "rate the finding by the part that is confirmed", a reviewer could defensibly rate N2 high or medium. I kept it high, wrote the condition as an inference, and opened U2.

11. **Running the existing system in design mode.** Precedence says: "Running the work (its tests, a script in a scratch directory) is allowed when it leaves the working tree as it was". In design mode the work is a document. Running the existing system that is read as evidence is only implied, by "run, read, or only seen" under Outside the scope. I ran a scratch copy with bytecode switched off.

12. **Where the record goes in design mode.** Precedence says: "The one write is the record at step 9, and it goes to the base branch". Step 3 says the ledger is read "as it is on the base branch". design-passes.md says: "There is no change and no base". This was not exercised, because no ledger exists, but a design review with a ledger would have to guess where to read it and where to write the record.

13. **Asking the author during step 2.** SKILL.md step 2 says: "For a part that cannot be understood, ask the author or list it under 'Not examined'." Design mode has a "Questions for the author" output. The skill does not say whether an unclear part of a design should stop the review for a question or be reported as one. I reported Q1 to Q4.

14. **Verdict wording for an approval request.** The template gives the verdict as: "<one sentence: the blocking findings by identifier, or that no confirmed finding blocks>". The user asked "before we approve it", and nothing maps the verdict onto approve or not approve. I wrote "Not ready to approve: ... block".

15. **A sensitivity point that is already false.** design-passes.md says: "A decision that flips when one assumption moves is a sensitivity point; report it even when the decision is sound." It does not say what to do when the assumption is already false and the decision is already a finding (the retention behind N6). I listed it in both places and cross-referenced them.

16. **Repetitive work in one context.** "Run each pass as its own read of the scope with its own questions". For a 51-line document, five passes read separately mostly found the same candidates again. Scenario-walk and Consistency each produced K1 and K2, and 14 of the 18 Failure-list reasons mapped onto candidates already raised. The work was required; the return on it was low for a document this size.

**Time per group** (wall clock from tool timestamps; about 8.5 min in total):
- Loading SKILL.md and design-passes.md: about 0.5 min.
- Step 1 (entry) and the Failure list: about 1 min.
- Step 2 (understand), including reading the existing code: about 1 min.
- Step 3 (ledger search): under 0.1 min.
- Step 4 (five passes, the probe script and the recorded searches): about 2.5 min.
- Steps 6 and 7 (sweep and refute): about 1.5 min.
- Step 10 (template and report): about 2 min.

Steps 5, 8 and 9 were skipped because there is no ledger.

**Working tree:** `git status` in the project shows "On branch main, nothing to commit, working tree clean". `git status --porcelain --ignored` prints nothing. HEAD is still `0076f4c`. Nothing was committed, and I changed no file under `/home/user/agent-skills/`.