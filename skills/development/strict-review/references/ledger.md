# Steps 5, 8 and 9 with a ledger

Read this at step 5 of SKILL.md, when step 3 found a review ledger. Without a ledger these steps are skipped.

## Step 5: targeted pass

- **Each check**: carry out its "How to look" and write one result line: found, not found (with what was searched), or not run (with the reason). A `mandatory` check must have a result line.
- **Each finding still open in scope**: is it still present? Do not raise it again; note its state for step 8.
- **Each closed finding in scope**: does the premise of its rejection or dismissal still hold? When its evidence has moved, say in the report where it is now. Add a note to the ledger only when the base branch moved it; a move made by the change under review is not on the base yet.
- **Each file with confirmed findings before**: read it in full, even where the change touches one line.

## Step 8: how each match is reported

Step 8 of SKILL.md says when two reports are the same finding. For each candidate that matches a finding in the brief:

- Same as a rejected or dismissed finding: do not raise it, unless there is new evidence or the premise of the decision no longer holds. Then say what is new. Without either, list it under "Earlier findings in scope" as raised again and not reported.
- Same as a fixed finding: when the candidate is confirmed, it is a regression. Report it under Findings with its existing identifier, marked as a regression, with the evidence as it is now. When it is unresolved, list it under Unresolved, and add a note to the fixed finding at step 9.
- Same as an open finding: report it once, under its existing identifier. At step 9, move it to `confirmed` or `rejected` with this review's verification; an unresolved candidate leaves it open with a note.

## Step 9: what to record

- Give each finding every field the report needs (trigger, what did not prevent it, the searches, what a fix must do), so that the report's finding blocks can be printed from the ledger.
- Before naming a class, list the keys already in use and reuse one whose root cause pattern fits.
- Record rejected candidates that match no finding too: they are what stops the next review from raising them again. Record unresolved candidates that match no finding as open, with what would settle them.
- Record a closed finding this review raised again as the README describes, so the ledger counts it.
- Record the names of the passes as `references/code-passes.md` or `references/design-passes.md` gives them.
- Do not dismiss anything; a dismissal is a person's decision. Do not write or change checks; learning from the ledger is a separate task the user starts.
