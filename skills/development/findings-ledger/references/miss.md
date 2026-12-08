# Miss

Read this before recording a miss: a defect that came to light outside a review (the Tasks table in SKILL.md).

A miss is the most valuable entry in the ledger: it is the only signal that says the reviews are too weak, and not too noisy.

1. **Verify it.** A miss is recorded as `confirmed`, so this task verifies it before recording, and is the verifier. Set `independent` as the README defines it: `true` when someone else reported the defect and this session checked the evidence itself, `false` when this session found it. Read the evidence at the commit where the defect was seen; when only the date is known, use the last commit before it (`git rev-list -1 --before=<date> HEAD`). Record that commit in `commit`. Reproduce the failure when a call or a test can show it without changing the working tree; when no caller in the repository links the reproduced code to the reported symptom, say so in `evidence_checked`. When it cannot be verified, record nothing and tell the user what would verify it.
2. **Match it** as in Record step 3 of SKILL.md. A miss that is an existing finding is not a new one: a `fixed` finding becomes `regressed`, a closed finding is reopened with the miss as its new evidence, and an open one gets a note.
3. **Raise it** with `"kind": "miss"`, `found_how`, `found_on`, and `introduced_by` when the commit that introduced it can be found (`git log -S '<quote>' -- <path>`). The tool prints the earlier runs that could have seen it and what it did to the class's check, as the README's Commands section describes. Note the status it says the check had before.
4. **The check block.** What to write depends on what the tool found:
   - A block it copied from the store (the tool says "copied from the store"): add the miss to `Sources`; its wording failed once, so do not reword it, propose a stronger form under Learn.
   - A skeleton it just created: fill in the rule, the root cause pattern, how to look, a scope as narrow as the evidence, and the sources. Derive "how to look" from what would have found this defect in the run that missed it. Read `references/learning.md` for the wording rules. Write it without asking: an outcome set its status. Leave "Confirmed by the user: no".
   - A block that was `candidate` or `active` before the miss: add the miss to `Sources`. Its wording failed once; do not reword it, propose a stronger form under Learn.
   - A block that was already `mandatory`: add the miss to `Sources` and nothing else. The check failed while it was required, so the next step is a type, a test or a lint rule, proposed under Learn.
   - A block that was `rejected`, `retired` or `mechanized` (the tool says "was rejected", "was retired" or "was mechanized"): add the miss to `Sources` and tell the user. For `rejected` or `retired`, an outcome has overridden their earlier decision; for `mechanized`, the mechanical gate let the class through. Ask whether the check stays `mandatory`, and change the status only on their answer.
   - When the miss lies outside the block's `Scope`, the check was not wrong, its scope was too narrow: add the miss to `Sources` and propose widening the scope under Learn. The runs the tool lists had the place in their scope; that is not the same as the check's scope.
   - Change nothing else in a block the user confirmed without asking.
5. **Name the pass that should have caught it.** For each run the tool listed, name the pass among its recorded passes whose question covers this defect. When a run recorded no passes, say so; do not guess one.
6. **When no run had covered the place,** say so: no review missed it, and the useful question is why the place was never in scope.
7. **Tell the user** the finding, the runs that covered it, the change to the check, and that the ledger files changed and are not committed. Offer Learn: a recorded miss is one of its triggers.
