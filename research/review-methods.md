# Review methods in the wild, and a proposal for self-tightening review skills

Research date: 2026-12-08.

Status: sections 6 and 7 hold the proposal as first written, with three skills. It was changed afterwards: two skills were drafted, `strict-review` (code and design modes) and `findings-ledger`. `WORKBENCH.md` records their state.

## Bottom line

1. The parts of a strict review method are well established and widely shared: evidence per finding, a separate refutation pass, new-versus-pre-existing separation, report-only reviewers, and an allowed empty result.
2. The parts of a findings record are also well established: stable identity, a small state machine, dismissal with a reason, and "absent is not fixed".
3. The learning half is weak everywhere. Every production learning loop found only *suppresses* findings, using precision signals. None records a missed defect and tightens a check afterward. Three public projects come close to a full loop (Every's compound-engineering plugin, gstack, Trail of Bits `code-improver`).
4. A growing record can make reviews worse. The research reports wrong lessons propagating, lessons written from one chance event misleading later runs, and model-written context files lowering task success.
5. Proposal: three skills sharing one ledger. One owns the ledger and the learning step; one is the code review method; one is the design review method. The proposal reuses the three-scope pattern already in `framework-design` (`judgment-memory.md`, `evolution.md`).

## How much of this was read first-hand

This session's network policy blocked most hosts. Label every claim below accordingly.

| Label | Meaning | Applies to |
|---|---|---|
| **Read** | Source file read in full or in the quoted part | Everything hosted on GitHub: all agent skills and prompts in section 1, Qodo PR-Agent, GitHub docs source, SARIF schema, DefectDojo docs, Trail of Bits reports, OpenVEX, Sherlock rules, Project Zero template, Google eng-practices, Kubernetes review docs, Rust RFC process, Chromium security docs. Also `code.claude.com` and Anthropic's blog and engineering posts. |
| **Summary** | Taken from a search-result summary of the page; numbers not checked against the source | All arXiv papers, CodeRabbit, Greptile, Cursor Bugbot, Semgrep, SonarQube, Kodus, Graphite, Fagan, Gilb, PSP, ODC, IBM Defect Prevention, ATAM, Nielsen, SmartBear, Tricorder, Code4rena, HackerOne, CWE, CISA |

Blocked hosts that would turn the "Summary" rows into "Read": `arxiv.org`, `docs.github.com`, `docs.oasis-open.org`, `docs.coderabbit.ai`, `www.greptile.com`, `cursor.com`, `semgrep.dev`, `developers.openai.com`, `research.trychroma.com`.

Seven quotes that the proposal leans on were re-checked against the downloaded files after the research agents reported. Six matched. One was a paraphrase and is quoted correctly below (Every's rule on conflicting learnings).

---

## 1. Agent skills and review prompts (all Read)

| Source | Shape | What is distinctive |
|---|---|---|
| [Anthropic `code-review` plugin](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/code-review/commands/code-review.md) | Gate, 4 parallel reviewers, one validation subagent per issue, drop unvalidated | "If you are not certain an issue is real, do not flag it." Its README still describes a 0–100 score with a cut at 80; the command no longer uses one. |
| [Anthropic `security-review`](https://github.com/anthropics/claude-code-security-review/blob/main/.claude/commands/security-review.md) | One finder, then one false-positive check per finding, drop confidence below 8 of 10 | 17 hard exclusions plus 12 "precedents": false-positive case law kept as a hand-maintained file. |
| [Claude Code managed Code Review](https://code.claude.com/docs/en/code-review) | Find, verify, rank and deduplicate, post | Severities Important / Nit / Pre-existing. `REVIEW.md` is read from the base branch, "never from the pull request's own changes". No automatic learning. |
| [OpenAI Codex review rubric](https://github.com/openai/codex/blob/main/codex-rs/prompts/templates/review/rubric.md) | Single reviewer, no verification pass | "pre-existing bugs should not be flagged"; "one must identify the other parts of the code that are provably affected"; "prefer outputting no findings". Whole-patch verdict. P0–P3. |
| [obra/superpowers](https://github.com/obra/superpowers/tree/main/skills/requesting-code-review) | Read-only reviewer with crafted context; at most five fix rounds, each with a scoped re-review | Specifies the *receiving* side ("Verify before implementing"). Requires a "Declined to judge" list so nothing is dropped silently. |
| [Every `ce-code-review`](https://github.com/EveryInc/compound-engineering-plugin/tree/main/skills/ce-code-review) | Reviewer batch returns JSON, a script merges and deduplicates, a fresh validator batch confirms | "An adequate change needs no findings." Validator: "Never use lack of disproof as evidence of confirmation." Agreement between same-model reviewers does not raise confidence. |
| [Every `ce-compound`](https://github.com/EveryInc/compound-engineering-plugin/tree/main/skills/ce-compound) | Writes one learning per run to `docs/solutions/<category>/` | The most complete memory loop found. See section 2. |
| [Trail of Bits skills](https://github.com/trailofbits/skills/tree/main/plugins) | `fp-check`: restate the claim, then six disproof gates. `variant-analysis`: exact pattern first, generalize one element at a time, stop when over half the matches are noise | Enforcement by hooks and return schemas instead of prose. "LLMs are biased toward seeing bugs and overrating severity". Divergences go to agents that did not produce them. |
| [Trail of Bits `code-improver`](https://github.com/trailofbits/skills/blob/main/plugins/code-improver/README.md) | Review-and-fix loop with a ledger on disk | "Every finding gets a stable id and one verdict (`fixed` / `rejected: reason` / `deferred`)." Reviewers "may not re-file a rejected finding without new evidence". Three oscillation detectors stop the loop. |
| [Sentry Warden](https://github.com/getsentry/warden) and [skills](https://github.com/getsentry/skills) | Verifier returns keep / revise / reject | Identity by a hidden comment marker (hash of title and description). `find-bugs` ends with an audit: files read, checklist items covered, areas it could not verify. |
| [gstack `/review`](https://github.com/garrytan/gstack/tree/main/review) | Parallel specialists, two severities | A blocker needs an exact `path:line`, a verbatim quote checked on disk, a trigger with trace, and caller and guard verification. "One root cause = one finding". |
| [BMAD `bmad-review`](https://github.com/bmad-code-org/BMAD-METHOD/tree/main/skills/core-tools/bmad-review) | Adversarial lens, then a separate triage step | "Find at least ten issues to fix or improve." See "Disagreements" below. |
| [OneRedOak design review](https://github.com/OneRedOak/claude-code-workflows/tree/main/design-review) and [gstack design-review](https://github.com/garrytan/gstack/tree/main/design-review) | UI review of the rendered page at three widths | Screenshot per finding; gstack keeps `design-baseline.json` for regression. |
| [Vercel `web-design-guidelines`](https://github.com/vercel-labs/agent-skills/tree/main/skills/web-design-guidelines) | Bundled rule list, pinned by hash | Output is `file:line - issue` only. |

### Shared by three or more sources

- A separate verification pass by an agent that did not produce the finding.
- Pre-existing issues excluded or reported in a separate section.
- `file:line` evidence required; Every and gstack also require a verbatim quote.
- An empty result is explicitly allowed.
- The reviewer does not fix.
- A table of rationalizations the reviewer must not accept from itself.

### Disagreements between sources

| Question | One side | Other side |
|---|---|---|
| Forced minimum number of findings | BMAD requires ten. Its changelog reports that the count requirement and "asking what is missing" raised residual-bug hit rate, while the cynical persona made no difference. | Codex, Anthropic, Every and gstack prefer an empty result. BMAD's own changelog also records that an earlier forced minimum "caused infinite review loops". |
| Confidence scale | 0–100 cut at 80; 1–10 cut at 8; five anchors; high/medium/low | Codex uses 0–1 with no cut; BMAD's adversarial lens uses none |
| Same-model agreement | Anthropic runs duplicate reviewers | Every's merge script does not count it as corroboration |
| Pre-existing defects | Anthropic and Codex drop them | BMAD grades them normally and defers them |
| Reviewer context | Anthropic's third bug agent sees the diff only | Trail of Bits, Every and gstack require tracing callers and guards |

---

## 2. Learning loops

### In public skills (Read)

| Design | Store | Read | Retire |
|---|---|---|---|
| Every `ce-compound` | Markdown files with frontmatter: `module`, `problem_type`, `component`, `severity`, `symptoms`, `root_cause`, optional `applies_when`, `status: stale`, `retire_when` | A `learnings-researcher` joins a review only when a cheap path or title search finds a match; it searches frontmatter, reads the first 30 lines of candidates, returns at most 5 | Refresh assigns Keep / Update / Consolidate / Replace / Delete. "Age alone is not staleness." |
| gstack `learnings.jsonl` | Append-only JSON lines per project under the home directory: `skill`, `type`, `key`, `insight`, `confidence`, `source`, `files` | At review start and per specialist | Confidence of observed and inferred entries loses one point per 30 days; entries whose files are gone are flagged stale |
| Trail of Bits `code-improver` | `ledger.json` per target | Every round | Within one run of the loop |
| BMAD `deferred-work.md` | Append-only | Not specified | None |

Two rules from Every's design are worth copying directly:

- **Cheapest durable form first.** Before writing a learning, try a test, a lint rule, or a condition in the coding standard. When a lesson recurs despite a learning, replace the learning with a stronger form.
- **Present evidence outranks the record.** "When a learning's claim conflicts with what you can observe in the current code or docs, flag the conflict explicitly rather than echoing the claim."

### In products (Read for Qodo, GitHub Copilot, Claude; Summary for the rest)

| Design | Systems | Known weakness |
|---|---|---|
| Rule written from a human reply | CodeRabbit Learnings, Semgrep `/remember`, Greptile | Any comment can become policy; no retirement unless someone prunes |
| Rule mined from accepted suggestions or human review history | [Qodo auto best practices](https://github.com/qodo-ai/pr-agent), Kodus, Cursor Bugbot | Learns only what was already suggested and easy to accept. Qodo caps it at 5 patterns. |
| Similarity filter over rejected comments | Greptile | Suppress-only and opaque; can hide a real defect that resembles a past nit |
| Stored fact, checked against the code before use, with expiry | [GitHub Copilot memory](https://github.com/github/docs) | The check is a model judgment. Repository scope only; code review "never appl[ies] stored user-level preferences". |
| Rule retired by a measured rate | ByteDance BitsAI-CR ("outdated rate"), Google Tricorder (disabled above 10% "not useful"), Google AutoCommenter, Uber uReview | Needs fleet-scale volume; the rates are proxies |

Greptile also reported that having a model score its own comments 1–10 and cutting at 7 did not work, because what counts as a nit differs by team (Summary).

**The gap.** Every signal above measures whether a raised finding was useful. No system found uses a defect that the review missed as a signal. All of these loops loosen; none tightens.

---

## 3. Human review methods

Read: [Google eng-practices](https://github.com/google/eng-practices/tree/master/review/reviewer), [Kubernetes production-readiness review](https://github.com/kubernetes/community/blob/master/sig-architecture/production-readiness.md), [Kubernetes API review](https://github.com/kubernetes/community/blob/master/sig-architecture/api-review-process.md), [Rust RFC process](https://github.com/rust-lang/rfcs/blob/master/README.md), [Chromium Rule of 2](https://github.com/chromium/chromium/blob/main/docs/security/rule-of-2.md), [OWASP threat modeling](https://github.com/OWASP/CheatSheetSeries/blob/master/cheatsheets/Threat_Modeling_Cheat_Sheet.md). Everything else in this section is Summary.

### How past findings become detection power

| Mechanism | Source | How it fails |
|---|---|---|
| Checklist built from your own defect log, ordered by frequency, kept short, revised | Humphrey, Personal Software Process | Grows without limit; blind to classes never seen |
| Causal analysis meeting, then an owned prevention action | IBM Defect Prevention Process (Mays 1990); Gilb's process brainstorming | Actions vague or untracked |
| Briefing from the common-error list at the start of each stage | IBM Defect Prevention Process | Becomes ritual reading |
| Compare where defects were caught with where they should have been caught | Orthogonal Defect Classification (Chillarege 1992) | Needs consistent classification |
| Root-cause a finding, then search for its siblings | Project Zero (17 of 41 in-the-wild 0-days in 2022 were variants of earlier bugs) | The fix covers one path only |
| Remove the class by construction | Google secure-by-design libraries; Chromium Rule of 2; poka-yoke | Costly; only for classes a machine can check |
| Estimate what remains from the overlap of independent reviewers | Capture–recapture; Gilb's exit criterion | Underestimates with few reviewers |
| Living questionnaire grown from past reviews and incidents | Kubernetes PRR ("Common feedback from reviewers"); AWS Operational Readiness Review | Grows without pruning |
| Lessons database | NASA | Recorded but not retrieved at the point of need: a 2002 audit found the system "requires users to search" |

### Rules that keep the loop honest

- Entry criteria before a review starts; exit by a stated criterion, not by the reviewer feeling done.
- Finding is separated from fixing; a follow-up verifies the rework (Fagan).
- Reviewers work independently before their results are combined (Nielsen, pre-mortem, capture–recapture).
- Classify before counting, with a fixed scheme.
- Every comment carries its weight: Google's "Nit:", Conventional Comments' blocking / non-blocking.
- Records are superseded, not edited (ADR practice).

### Design review specifically

- **Kubernetes PRR**: a fixed questionnaire (rollout, rollback, monitoring, dependencies, scalability, troubleshooting), answered by the author and reviewed by a separate team because the "outsider" view "helps identify otherwise missed items".
- **Kubernetes API review**: the process "should generate documentation of undocumented conventions". The review output feeds the convention document.
- **Rust RFC**: the template forces Drawbacks, Rationale and alternatives, Prior art, Unresolved questions.
- **ATAM**: scenarios ranked by importance and difficulty; outputs are risks, non-risks, sensitivity points and tradeoff points.
- **Pre-mortem** (Klein): assume the project failed, each person independently writes why.
- **Perspective-based and scenario-based reading**: each reviewer takes one stakeholder's view. In the cited experiments these beat generic checklists, and checklist reviewers "were no more effective than Ad Hoc reviewers" (Porter, Votta, Basili 1995).
- **UI**: Nielsen's heuristic evaluation, with independent evaluators and a 0–4 severity from frequency, impact and persistence.

### Where human methods do not transfer

- Rate limits exist for fatigue. A model's failure is the opposite one: too many plausible findings.
- Overlap estimates assume independent reviewers. Several runs of one model are correlated, so overlap overstates coverage. This is an inference from the method's assumptions, not a measured result.
- A person carries their checklist in their head. A model needs the right entries placed in front of it at the right moment, which is exactly where NASA's system failed.

---

## 4. Managing findings over time

Read: [SARIF 2.1.0 schema](https://github.com/oasis-tcs/sarif-spec/blob/main/sarif-2.1/schema/sarif-schema-2.1.0.json), GitHub code scanning docs source and API description, [DefectDojo docs](https://github.com/DefectDojo/django-DefectDojo/tree/master/docs/content), [OpenVEX spec](https://github.com/openvex/spec/blob/main/OPENVEX-SPEC.md), [Sherlock judging rules](https://github.com/sherlock-protocol/sherlock-v2-docs), [Project Zero root-cause template](https://github.com/googleprojectzero/0days-in-the-wild/blob/main/0day-RCAs/template.md), Trail of Bits published reports, PHPStan / Psalm / ESLint / Ruff / Rust documentation. SonarQube, Semgrep, Code4rena, HackerOne, CWE and CISA are Summary.

### Identity: what makes two findings "the same"

| Basis | Used by | Trade-off |
|---|---|---|
| Location | GitHub (hash of the flagged line's content), PHPStan (path and count) | Cheap; breaks when the line is edited. DefectDojo documents the result: the old finding closes and a new one opens when only a line number changed. |
| Rule or pattern | Semgrep (`match_based_id`: path, rule, pattern; ignores line position) | Survives moves; needs a stable rule name, which a prose finding lacks |
| Root cause | Code4rena, Sherlock ("based on the root cause", even "in multiple places") | The only basis that fits prose; it is a judgment. Code4rena's test makes it usable: would one reasonable fix remove both? |

SARIF allows layering these: several partial fingerprints plus one identifier assigned once results are matched.

### States the sources agree on

| State | Required on entry |
|---|---|
| open | identity, class, location, evidence, first seen, review run |
| confirmed | who verified, what evidence was checked |
| fixed | reference to the fix, verified by re-review |
| partially fixed | what remains (Trail of Bits fix reviews) |
| dismissed | reason from a fixed list, free-text justification, who, when, when to re-check |
| duplicate | the earlier finding it duplicates |
| absent | last seen; not observed again and not verified |
| regressed | the change that reintroduced it |

Rules:

- A fixed finding that reappears reopens automatically (DefectDojo, SonarQube, Mozilla).
- A dismissed finding that reappears stays dismissed while the dismissal still holds (GitHub, DefectDojo).
- Absent is not fixed. DefectDojo documents the failure: a partial scan imported as a full one closes everything it did not cover. Each review must record its scope.
- A model's own dismissal is a separate provisional state (Semgrep's "Provisionally ignored").

### Dismissal

- Reasons, merged: false positive, not applicable, accepted risk, will not fix, mitigated elsewhere, by design, duplicate, known issue. OpenVEX requires a justification for "not affected" and offers five precise ones, for example `vulnerable_code_not_in_execute_path`.
- Only DefectDojo's risk acceptance has an expiry (180 days by default; the finding becomes active again).
- Tie a dismissal to its premise. Rust's `#[expect(lint, reason = "…")]` raises a warning when the lint stops firing; PHPStan and ESLint report baseline entries that no longer match.
- Scope a false positive to the instance. DefectDojo warns that "a loose match key can silently dismiss unrelated Findings".

### Instance and class

A finding is one occurrence. A class is the kind of defect. Only the class transfers to future reviews and other projects. Project Zero's template has both: the bug itself, then "Bug class", "Areas/approach for variant analysis", "Found variants", "Ideas to kill the bug class". Trail of Bits' variant skill adds what to store on the class: the root-cause statement, the search pattern, the false-positive shapes grouped by reason, and the patterns that failed.

### Other vocabulary worth borrowing

- Severity and difficulty as two fields (Trail of Bits); severity and affected version as two fields (Chromium).
- Outcomes named as actions, not scores: Track / Attend / Act (CISA SSVC).
- Gate on new code only (SonarQube "Clean as You Code").

---

## 5. Research evidence (papers are Summary; Anthropic pages and GitHub READMEs are Read)

### What improves a model's review

| Effect | Tactic | Evidence |
|---|---|---|
| Fewer wrong findings | Separate verifier per finding; evidence per claim; narrow scope with a cap on nits; explicit exclusion lists; tool or execution access | BitsAI-CR reports about 75% precision; Anthropic reports under 1% of findings marked incorrect (internal, no method given); OpenAI reports accepting lower recall for signal |
| More real findings | Several independent passes, merged and then filtered; narrow specialist passes in separate contexts | SWR-Bench (arXiv 2509.01494) reports a relative F1 gain of up to 43.67% |
| Weak or negative | "Look again" reflection loops; longer reviewer prompts; adding whole-repository context; telling the model to distrust comments | CR-Bench (arXiv 2603.11078): a reflection loop raised recall about 6 points and cut signal-to-noise from 5.11 to 1.95. arXiv 2603.00539: more elaborate prompts fail more correct code. |

### Biases with reported evidence

- **Author claims.** Pull-request text saying the code is safe suppresses detection (arXiv 2603.18740). Removing unverifiable comments worked better than instructing distrust (arXiv 2610.32876). A second study found comment attacks non-significant in aggregate (arXiv 2602.16741), so this is contested.
- **Own work.** Models rate code as more correct when it is framed as theirs (arXiv 2603.04582). Anthropic's harness post reports agents "reliably skew positive when grading their own work" (Read).
- **Over-generation.** "A reviewer that's asked to find problems will always find *something*" (Claude Code best practices, Read).
- **Blind spots by class.** Misses cluster in races, timing and authorization (arXiv 2602.16741).

### What the research says about a growing record

- **ACE** ([README](https://github.com/ace-agent/ace), Read): itemized entries with an identifier and `helpful` / `harmful` counters, updated by small deltas. Rewriting the whole context in one pass erodes detail.
- **Experience-following** (arXiv 2505.16067): agents copy retrieved records, so wrong ones spread. Selective addition plus deletion did better than plain growth.
- **One chance event** (arXiv 2610.33029): a lesson written from a single unlucky failure made later runs choose the worse option 11.6% of the time against 0.4%.
- **Context files** (arXiv 2602.11988): model-written files slightly reduced agent success; human-written ones added about 4%; both raised cost by over 20%.
- **Retrieval** (arXiv 2511.05302): one retrieved past review helped most; more degraded results through "conflicting cues".
- **Provenance** ([WikiTrace](https://github.com/yukyeongleee/wikitrace), Read): "Memory can make an agent fail a task it solves without memory." Linking each insight to its source run gave the lowest regression.

### What history predicts

Prior fix count per file, recency, relative churn, change size, and author experience with the file all predict defects (Summary). Google deployed a ranking of bug-prone files and saw no change in developer behaviour, because a risk flag came with nothing to do. A prediction is only useful with a concrete check attached.

---

## 6. Proposal

### Three skills

| Skill | Owns | Runs when |
|---|---|---|
| **Findings ledger** (working name) | The record: identity, states, dismissal rules, reconciliation on re-review. Also the learning step that turns outcomes into checks. | After any review, on triage, on re-review, and on request for the learning step |
| **Code review method** | The strict procedure for reviewing code or a change | On request |
| **Design review method** | The same loop with different passes and evidence rules, for designs, specs, decision records and interfaces | On request |

Why three: the ledger is the part that grows, and it should accept findings from any reviewing skill, including the existing `unconvinced-review`, `what-would-john-ousterhout-do`, `skill-final-review` and `framework-design` Review. Code and design review differ in triggers and in what counts as evidence, so one description would not route both well.

The two method skills carry a short inline contract for writing a ledger entry, and defer to the ledger skill when it is installed. `framework-design` already treats the standards memory this way.

### The review loop (both method skills)

| Step | Rule | From |
|---|---|---|
| 1. Entry | State the scope and what is out of scope. Record the commit. Refuse or split oversized scope. | Fagan; DefectDojo's partial-scan failure |
| 2. Understand | State what the change or design is for, from the artifact itself. Author descriptions are claims to check. | Google eng-practices; `unconvinced-review` |
| 3. Brief | Build a short brief from the ledger: active checks whose scope matches the touched paths, open and dismissed findings in scope, and files with prior fixes. Keep it out of step 4. | PSP; IBM kickoff; history signals |
| 4. Independent passes | Run finding passes that do not see the brief. Each pass has one perspective. | Perspective-based reading; experience-following results |
| 5. Targeted pass | Run each check in the brief as a question with a concrete search, and report a result for every check, including "ran, nothing found". | Google's bug-prediction result |
| 6. Sibling sweep | For each candidate, write the root cause in one sentence and search the rest of the scope for the same shape. | Project Zero; Trail of Bits `variant-analysis` |
| 7. Refute | A context that did not produce the finding tries to disprove it. Status: confirmed, rejected, or unresolved. | Anthropic, Every, Trail of Bits |
| 8. Reconcile | Match candidates to ledger entries by root cause. A rejected or dismissed entry is not raised again without new evidence. A fixed entry that reappears is a regression. | Trail of Bits `code-improver`; Code4rena |
| 9. Report | Findings with evidence, a separate section for pre-existing ones, the list of what was not examined, the result of each brief check. An empty result is valid. | Sentry audit; superpowers "Declined to judge" |
| 10. Record | Append to the ledger: the run with its scope, new findings, state changes. The reviewer does not fix. | All |

Steps 3–5 are the answer to the main risk. The record informs a second pass and cannot narrow the first one. This ordering is my design inference from the research in section 5; no source tests it directly.

### What "stricter over iterations" means

Stricter is defined as checks added and evidence required, never as more prompt text.

| Event recorded in the ledger | Effect on later reviews |
|---|---|
| A defect is found later in scope a past review covered (a **miss**) | Record which pass should have caught it. A check for that class becomes mandatory in matching scope. |
| A class is confirmed in two or more reviews | Propose a mechanical check (test, lint rule, type). When it exists, the review check is replaced by it. |
| A class recurs despite an active check | Escalate to the stronger form; do not reword the check. |
| A class is rejected repeatedly with stated reasons and never confirmed | Retire the check. Keep it marked rejected so it is not inferred again. |
| A dismissal's premise changes (the code, the requirement) | The dismissal lapses and the finding reopens. |

The first row is what no source does. The thresholds are defaults the user can change, and they must be small counts: Tricorder's 10% rule and similar rates need fleet-scale volume that one person's ledger will never reach.

### Three scopes, matching `framework-design`

| Scope | Holds | Promotion rule |
|---|---|---|
| Project ledger, in the repository | Finding instances, review runs, project-specific checks | Written by every review |
| Private cross-project store (the standards memory, where the user keeps one) | Classes as conditional rules: "when X, check Y", with root-cause pattern, search method, false-positive shapes, failed patterns, counters, and source finding identifiers | Only with an outcome: a fix verified, a miss recorded, or the user's confirmation. Support from two projects before it applies everywhere. |
| The skill's own references | A seed catalog from public sources, and lessons in generic form with no project identifiers | Only on the user's request, as `evolution.md` already does |

"Out of project" context therefore arrives two ways: the private store carries the user's own classes between projects, and the seed catalog carries public ones (Anthropic's precedents list, Trail of Bits' false-positive patterns, Kubernetes API conventions, Ousterhout's red flags).

### Entry fields

**Finding**: identifier; class; anchor (path and symbol, not line number); root-cause sentence; evidence (verbatim quote with `path:line` at a named commit); consequence; severity; introduced by this change or pre-existing; verification status; state and its history (date, who, reason); for a dismissal, the premise and when to re-check; review run.

**Class**: identifier; conditional rule; root-cause pattern; how to search for it; false-positive shapes; patterns that failed; counters for raised, confirmed, rejected and missed; source findings; scope; status (candidate, active, retired, rejected); the mechanical check that replaced it, if any.

### Guards on the record

- Entries are itemized and changed by small edits. The file is never rewritten in one pass.
- A model proposes; an outcome or the user promotes.
- Present code outranks the record. A conflict is reported, not resolved silently.
- The ledger is read from the trusted branch, not from the change under review.
- Only entries matching the change are loaded, within a size limit.

### Fit with this repository

- `unconvinced-review` already has the evidence hierarchy and the four-part finding (observation, contradiction, evidence, consequence). The new method should reuse both.
- `real-terms` governs the words "review" and "inspection". A recorded procedure with a ledger moves closer to the standard definitions, and the skills should say plainly which criteria they meet.
- `optimize-context` owns audits of accumulated context; ledger staleness checks should defer to it.
- `decorative-tests` applies when a class is escalated to a test: the test must be able to fail.
- `gate-map` is where an escalated check should appear.
- Each skill needs a `WORKBENCH.md` entry from the Scope stage on.

## 7. Decisions needed before drafting

| Decision | Recommendation | Reason |
|---|---|---|
| Number of skills | Three | See "Three skills" |
| Does "design review" include UI design? | Software design only; UI as a later reference file | The repo's existing design skills are about software design. UI sources are covered in sections 1 and 3 if wanted. |
| Forced minimum findings | No | BMAD's own record shows both the gain and the looping. Use the "what is missing" question and the not-examined list as the recall device instead. |
| Ledger format | Markdown entries for classes; JSON lines plus a small script for finding instances | Classes are read by people and models; instances need mechanical counting and stable identifiers |
| Confidence | No self-scored number; the refutation status only | Greptile's report; no evidence found for self-reported confidence without a separate verifier |
| Hosts without subagents | Keep the step order in one context and say that the refutation pass was not independent | The independence claim must stay true |
