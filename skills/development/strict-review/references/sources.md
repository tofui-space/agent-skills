# Sources

Where the rules of this skill come from.

- **Read**: the source text was read when this skill was written.
- **Summary**: known from a summary of the source. Check the source before quoting it or relying on a detail.

The only number taken from a source is the stop rule for sibling searches: stop generalizing when more than half of the hits are noise.

| Rule in this skill | Origin | Status |
|---|---|---|
| Approve on evidence, not opinion; read and understand every line, or ask | Google engineering practices, code review guide | Read |
| A finding needs a location and a verbatim quote; an unsupported one is dropped | Anthropic `code-review` plugin; Every `ce-code-review`; gstack `/review` | Read |
| A separate pass tries to refute each finding; the absence of a disproof is not a confirmation | Anthropic `security-review`; Every `ce-code-review` validator; Trail of Bits `fp-check` | Read |
| Pre-existing defects are reported apart from those the change introduced | Claude Code managed review; OpenAI Codex review rubric; Every `ce-code-review` | Read |
| The reviewer does not fix | OpenAI Codex review rubric; Sentry `find-bugs` | Read |
| An empty result is preferred over an invented finding | OpenAI Codex review rubric; Anthropic `code-review` plugin | Read |
| No forced minimum number of findings; ask "what is missing?" instead | BMAD `bmad-review` and its changelog, which records both the gain from the question and review loops caused by a forced count | Read |
| List what was not examined and what was declined | Sentry `find-bugs`; superpowers `requesting-code-review` | Read |
| Review instructions and records are read from the base branch, not from the change | Claude Code managed review documentation | Read |
| Root-cause a finding, then search for the same pattern; generalize one element at a time, and stop when more than half of the hits are noise | Project Zero root-cause analysis template; Trail of Bits `variant-analysis` | Read |
| A rejected finding is not raised again without new evidence; stop a fix loop that does not converge | Trail of Bits `code-improver` | Read |
| Same-model agreement between passes is not corroboration | Every `ce-code-review` | Read |
| A fixed questionnaire for operation: rollout, rollback, monitoring, dependencies, limits | Kubernetes production-readiness review | Read |
| A design proposal states drawbacks, alternatives and open questions | Rust RFC process | Read |
| Threat questions asked per boundary and per flow | OWASP threat modeling cheat sheet | Read |
| The review finds and does not fix; rework is verified in a follow-up; entry and exit criteria | Fagan, software inspection (1976) | Summary |
| Each reviewer reads from one stakeholder's perspective | Basili et al., perspective-based reading (1996) | Summary |
| Scenarios ranked by importance; risks, non-risks and sensitivity points as outputs | SEI, Architecture Tradeoff Analysis Method | Summary |
| Assume the project failed and write the reasons before looking | Klein, project pre-mortem (2007) | Summary |
| Independent evaluators first, then combine | Nielsen, heuristic evaluation | Summary |
| An author's statement that code is safe lowers detection; removing such text works better than distrusting it | Research on framing effects in model-based review, 2026: arXiv 2603.18740 and 2610.32876; contested in aggregate by arXiv 2602.16741 | Summary |
| A model rates work as more correct when it is presented as its own | Research on self-attribution in model judgment, 2026: arXiv 2603.04582; Anthropic engineering notes on evaluator agents (Read) | Summary |
| Repeated "look again" loops raise recall and lower the share of useful findings | Review benchmark results, 2026: CR-Bench, arXiv 2603.11078 | Summary |

These rules are this skill's own design. They follow from the research above and are not tested by any source:

- The brief is built before the independent passes and first used after them.
- Work written by the reviewer gets a readiness check and not a review; when it wrote part, the rest is reviewed.
- A suspicion the user names is checked first, as its own item, and its state opens the verdict.
- A finding blocks only when the change causes it, it lies in the work, the author could have avoided it, and it agrees with this review's other findings and earlier positions; a reversal needs new evidence.
- One finding is one mechanism at one anchor; the same mechanism at another anchor is a separate finding of the same class. The anchor is where the mechanism is stated; a place that only relies on it is a searched sibling, not another anchor.
- The size limits for a small scope (about 200 changed lines, about 2,500 words) and the number of passes run under them.
- The design end states "question for the author" and "gap", and the rule that a candidate turning on both a missing fact and a missing decision is a question.
- The ledger entry is written on the base branch, never into the work under review.
- A separate context is a fresh agent that can open and search the files in scope where they are; a pasted copy does not count.
- An unresolved candidate carries the severity it would have if confirmed; an ambiguity is confirmed when one of its readings breaks a stated goal.
