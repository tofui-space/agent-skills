# Readiness mode

Read this when Modes in SKILL.md sends work here: work the reviewer wrote, in this session or an earlier one it can see, that is about to be committed, pushed or sent to review, or the reviewer's own part of a review.

Use it before such work is committed, pushed or sent to review.
Skip it when the change touches no code, configuration or tests, or when the user says to commit without running anything; say which steps were skipped.
It produces the entry evidence that step 1 of a real review asks for.
Here the author checks its own work, so it may edit: step 3 removes what the task did not need. Inside a review of partly own work it does not edit (see Modes).
It is not a review, because the author cannot review their own work independently.

A review by other people costs their time, and its findings can be recorded against the author and have consequences for them.
The review must therefore never be the first place a defect in this work can show.

1. Run the project commands on the final state, after the last edit. Keep the output.
2. Exercise the changed behavior itself, not only its tests: call it, run it, or walk the changed path with a real input and a failing input.
3. Read the full diff. Remove what the task did not need.
4. For each new test, show that it fails when the behavior it covers is broken.
5. Write the known gaps: what was not run, what could not be checked, what is assumed. These go into the commit or review description. A gap the author states is a different thing from a gap the reviewer has to find.
6. Report: each project command with its result, what was exercised and how, and the gaps. If a command fails, the work is not ready; say so in the first line, after the state of any suspicion the user named, and do not commit, push or send it. Then run the same command on the base, in a separate worktree: the commit the work started from, which is the last commit before its first edit. When the same tests or rules fail there with the same messages, the failure is pre-existing: report it, and it does not block. Otherwise the failure is in the work: fix it and rerun from step 1, at most twice; after that, report the failure and ask.

Do not describe the work as verified beyond what steps 1 to 4 showed.
