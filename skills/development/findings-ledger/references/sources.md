# Sources

Where the rules of this skill come from.

- **Read**: the source text was read when this skill was written.
- **Summary**: known from a summary of the source. Check the source before quoting it or relying on a detail.

Thresholds and limits in this skill are its own defaults.
No source gives numbers that fit a single project's ledger.

| Rule in this skill | Origin | Status |
|---|---|---|
| States for a result relative to an earlier run; suppression with a status and a justification; several partial fingerprints for one identity | SARIF 2.1.0 schema (OASIS) | Read |
| A dismissal needs a reason from a fixed list | GitHub code scanning alert documentation | Read |
| "Not seen" is not "fixed": a partial scan must not close what it did not cover; record each run's scope | DefectDojo documentation on reimport | Read |
| A risk acceptance expires and the finding becomes active again | DefectDojo documentation on risk acceptance | Read |
| A false-positive mark that matches loosely dismisses unrelated findings | DefectDojo documentation on false-positive history | Read |
| "Not affected" must carry a justification | OpenVEX specification | Read |
| Two reports are one finding when they share a root cause | Sherlock judging rules; Code4rena judging criteria | Read; Summary |
| Record the defect class beside the instance; search for variants; ask how to remove the class | Project Zero root-cause analysis template | Read |
| Start from an exact pattern, generalize one element at a time, record patterns that failed | Trail of Bits `variant-analysis` skill | Read |
| Every finding has a stable identifier and one verdict; a rejected finding is not filed again without new evidence; stop a fix loop that does not converge | Trail of Bits `code-improver` | Read |
| Choose the strongest durable form before writing a lesson; when a lesson comes back, replace it with a stronger form | Every `compound-engineering` plugin, `ce-compound` | Read |
| When a stored lesson conflicts with the current code, report the conflict | Every `compound-engineering` plugin, `learnings-researcher` | Read |
| An entry whose files are gone is stale | gstack `learn` | Read |
| A suppression is tied to its premise and is reported when the premise ends | Rust `#[expect]`; PHPStan, ESLint and Ruff reports of unmatched suppressions | Read |
| Itemized entries with counters, changed by small edits; one full rewrite erodes detail | ACE: Agentic Context Engineering (project README) | Read |
| A review checklist built from one's own defect records, kept short and revised | Humphrey, Personal Software Process | Summary |
| Causal analysis of defects, then a prevention action with an owner | Mays et al., IBM Defect Prevention Process (1990) | Summary |
| Compare where defects were found with where they should have been found | Chillarege et al., Orthogonal Defect Classification (1992) | Summary |
| Retire a check when people stop finding it useful | Sadowski et al., static analysis at Google (Tricorder) | Summary |
| Stored records are copied by later runs, so wrong ones spread; a lesson from one chance event misleads | Research on agent memory, 2025 to 2026 | Summary |

These rules have no source; they are this skill's own design:

- Recording a miss and making the matching check mandatory. No review system examined for this skill uses a missed defect as a signal; they use only whether a raised finding was accepted.
- Deciding whether an earlier run covered a miss from its scope, its date and, when git can tell, whether its commit contained the defect.
- Counting closed findings that reviews raise again as noise against the class's check.
- Writing the record in a worktree of the base branch, so that a change does not carry the record that judges it and concurrent branches do not hand out the same identifiers.
