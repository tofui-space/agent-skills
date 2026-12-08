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

**Verdict:** <one sentence: the blocking findings by identifier, or that no confirmed finding blocks. When the user named a suspected defect, open with its state after step 7: confirmed (identifier), ruled out (refuting evidence), unresolved (what would settle it) or untested (why). When the user asked whether to approve or merge, answer that next>

## Basis

- Mode: <code | design | follow-up>
- Scope: <paths in scope>; left out on purpose: <paths>; read as evidence: <paths>
- Reference point: <commit of the work and of its base | document version and date, the commit it was read at, and the commit of the existing system compared>
- Reviewer: <did not write the work | wrote part of it: which part, checked under Readiness | made the fixes under follow-up>
- Contexts: <separate: passes and refutation ran without each other's results | one: neither the passes nor the refutation were independent, and the passes saw the author's description and any suspicion the user named>
- Entry evidence: <code: present | absent | failed, the project commands run at entry with results, and the tests the change removes, skips or weakens | design: which entry conditions are stated and which are missing>
- Claims checked: <each claim of the author, and whether it held, with the finding that shows it did not>
- Ledger: <at <path>, read and written in <place> and not committed | none: this review started without history and leaves none>
- Passes: <those that ran>; not run: <those left out, with the reason>
- Run: <what was executed, or "nothing was executed; findings rest on reading">

## Findings

<one block per confirmed finding, highest severity first; a regression keeps its identifier and is marked>

## Pre-existing findings

<a review of a change, or of a revision of a design reviewed before: confirmed findings whose consequence occurs at the base too. What the change adds to one is a finding of its own under Findings>

## Unresolved

<one short entry per candidate neither confirmed nor refuted, not a full finding block: identifier, the severity it would have if confirmed, the candidate in one line, and what would settle it>

## Questions for the author

<each decision nobody has made that a candidate turns on, such as a trade-off: the choice, and why its answer matters>

## Raised and refuted

<one line each: the candidate and the evidence that refuted it, quoted and located, or the search that found nothing>

## Checks from the ledger

<one line per check: class, found | not found | not run, and what was searched or why it was not run>

## Earlier findings in scope

<one line per finding whose state this review bears on: verified as fixed, came back, still present, raised again and not reported, evidence moved; and each candidate held back because it reverses an earlier position without new evidence, with that position>

## Not examined

<files, paths, behaviors or sections in scope that were not read or could not be checked, with the reason>

## Outside the scope

<siblings or defects seen outside the scope, with how far each was checked: run, read, or only seen>
```

Design mode adds, after "Questions for the author":

```markdown
## Gaps

<each part the passes ask for that the document does not have and no stated goal requires: the sections searched, and what the gap leaves open>

## Sensitivity points

<decisions that depend on one assumption that holds today, with the assumption; an assumption already false is a finding>

## Non-risks

<decisions a pass examined and found sound: the decision quoted and located, and what was checked>
```

**What blocks.** Confirmed high findings block when they pass the four questions in "What may block" of SKILL.md. Pre-existing findings, findings outside the scope, trade-offs, and reversals without new evidence never block; the verdict may name them, without calling them blocking.
A medium blocks only when the user or the project's rules say that mediums block; otherwise the verdict names it without calling it blocking.
With several blocking findings, name them by identifier in the verdict and leave the descriptions to their blocks.

## One finding

Code:

```markdown
### <identifier> · <severity> · <title>

- **Root cause:** <one sentence naming the mechanism>
- **Evidence:** `<verbatim quote>` (<path:line>)
- **Trigger:** <the input, state or sequence that reaches it, and through which caller>
- **Consequence:** <what goes wrong, for whom>
- **Not prevented by:** <the guard, type or test looked for, and what was found>
- **Verified:** <how it was confirmed, and by a separate context or the same one>
- **Siblings searched:** <each search of step 6, with what it found>
- **A fix must:** <the condition that has to hold afterwards>
- **Class:** <defect class key; only when a ledger exists>
```

Design:

```markdown
### <identifier> · <severity> · <title>

- **Root cause:** <one sentence naming the mechanism>
- **Evidence:** `<verbatim quote>` (<path § heading>), or for something missing: the sections and terms searched
- **Condition:** <the scenario in which the design fails>
- **Breaks:** `<goal, requirement or constraint>` (<path § heading>)
- **Consequence:** <what happens if it is built as written>
- **Verified:** <how it was confirmed, and by a separate context or the same one>
- **Siblings searched:** <the other sections of the same kind that were checked, or that there are none>
- **A fix must:** <the condition that has to hold afterwards>
- **Class:** <defect class key; only when a ledger exists>
```

Use the ledger's identifier when the finding is recorded, for example `F-0012`; the ledger's tool can print these blocks from the ledger.
A regression keeps the identifier of the fixed finding, and its title ends with "(regression of a fixed finding)".
Without a ledger, number the findings `N1`, `N2` in report order, and leave out the Class line.

"A fix must" states the condition to restore, in one line.
It is not a patch and not a design for one.

## Wording rules

- One finding per mechanism at one anchor, as step 8 of SKILL.md defines it.
- Quotes are verbatim and short: the lines that show the defect, not the whole function.
- State an inference as an inference, in the sentence that makes it. Do not state as fact what was not opened and read.
- A confirmed finding may point at an unresolved item for the part of its consequence that depends on it; say so in the consequence.
- No praise section and no summary of what the change does well. The basis and the non-risks carry what is sound.
- No remarks about the author. The subject of every sentence is the code or the document.
- No hedging words in place of a verification state. A candidate that is not confirmed goes under "Unresolved".

## When there is no finding

```markdown
**Verdict:** No confirmed finding. <n> candidates were raised and refuted; <m> are unresolved.
```

Then the basis, the refuted candidates, the check results and "Not examined", as above.
The value of an empty report is in those sections: they show what the absence of findings covers.
