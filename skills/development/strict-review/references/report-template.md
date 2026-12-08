# Report template

## Contents

- Order of the report
- The template
- One finding
- Wording rules
- When there is no finding

## Order of the report

The verdict comes first, then the basis the verdict rests on, then the findings.
A reader who stops after five lines must know whether something blocks, and how far the review can be trusted.

Leave out a section that has no content, except "Not examined": write "Nothing in scope was left unexamined" when that is true.

## The template

```markdown
# Review: <target>

**Verdict:** <one sentence: what blocks, or that no confirmed finding blocks>

## Basis

- Mode: <code | design | follow-up>
- Scope: <paths in scope>; left out on purpose: <paths>
- Reference point: <commit of the work and of its base, or document version and date>
- Reviewer: <did not write the work | wrote part of it>; passes ran in <separate contexts | one context>
- Entry evidence: <checks the author supplied, or checks run at entry, with results>
- Record: <ledger at <path>, read from <branch> | no ledger: this review started without history>
- Passes: <those that ran>; not run: <those left out, with the reason>
- Run: <what was executed, or "nothing was executed; findings rest on reading">

## Findings

<one block per confirmed finding, highest severity first>

## Pre-existing findings

<confirmed findings that were present before the change>

## Unresolved

<candidates neither confirmed nor refuted, each with what would settle it>

## Raised and refuted

<one line each: the candidate and the evidence that refuted it>

## Checks from the record

<one line per check: class, found | not found | not run, and what was searched>

## Earlier findings in scope

<one line per finding whose state this review bears on: verified as fixed, came back, still present>

## Not examined

<files, paths, behaviors or sections in scope that were not read or could not be checked, with the reason>

## Outside the scope

<siblings of a finding seen outside the scope; not investigated>
```

Design mode adds, after "Unresolved":

```markdown
## Questions for the author

<each question, and why its answer matters>

## Sensitivity points

<decisions that depend on one assumption, with the assumption>

## Non-risks

<decisions examined and found sound, one line each with the reason>
```

## One finding

```markdown
### <identifier> · <severity> · <title>

- **Root cause:** <one sentence naming the mechanism>
- **Evidence:** `<verbatim quote>` (<path:line, or path § heading>)
- **Trigger:** <the input, state, sequence or scenario that reaches it>
- **Consequence:** <what goes wrong, for whom>
- **Verified:** <how it was confirmed, and by a separate context or the same one>
- **A fix must:** <the condition that has to hold afterwards>
- **Class:** <defect class key>
```

Use the ledger's identifier when the finding is recorded, for example `F-0012`.
Without a ledger, number the findings `N1`, `N2` in report order.

"A fix must" states the condition to restore, in one line.
It is not a patch and not a design for one.

## Wording rules

- One finding per root cause. Several places with the same cause are one finding with several evidence lines.
- Quotes are verbatim and short: the lines that show the defect, not the whole function.
- State an inference as an inference, in the sentence that makes it. Do not state as fact what was not opened and read.
- No praise section and no summary of what the change does well. The basis and the non-risks carry what is sound.
- No remarks about the author. The subject of every sentence is the code or the document.
- No hedging words in place of a verification state. A candidate that is not confirmed goes under "Unresolved".

## When there is no finding

```markdown
**Verdict:** No confirmed finding. <n> candidates were raised and refuted; <m> are unresolved.
```

Then the basis, the refuted candidates, the check results and "Not examined", as above.
The value of an empty report is in those sections: they show what the absence of findings covers.
