# Private study-preparation workspace

Start with **CVE-2025-55295/worked-example.md**. It contains the first evidence-backed draft and explains what has and has not been verified.

The full walkthrough is `docs/study-preparation.md` in the project root.

Each of the 12 CVE folders contains:

| File | Who uses it | Purpose |
|---|---|---|
| material.json | Researcher | Draft shared context, condition materials and provenance. Ground truth remains null. |
| researcher-plan.json | Study author only | Original shortlist proposal, including planned recommendation and error status. |
| rubric.md | Study author, then adjudicators | Evidence-backed rationale for a response; not part of an independent review packet. |
| reviews/reese.json | Reese | Blank independent response review. |
| reviews/pi.json | PI | Blank independent response review. |
| adjudication.json | Both, after separate review | Record disagreements, resolution and final answer. |
| pilot-notes.md | Pilot facilitator | Comprehension, interface, ambiguity and timing observations. |

Only the qBit Manage folder currently has collected evidence, an authored hypothetical deployment, and a draft answer-blind review packet. The other 11 folders are templates, not completed evidence packets.

**Do not give reviewers the whole preparation directory before their independent judgments.** For the worked case, use the `review-bundle` directory, which contains only the scenario, source evidence, response definitions, packet hash and a blank review form. It omits proposed answers and seeded-error information. No files have been sent to anyone.

Keep your original annotation files unchanged. These files are new study-development artifacts; they do not alter the original Cohen's kappa data. All preparation artifacts are kept under the private ignored folder, with owner-only permissions.

Next researcher action: inspect whether the worked qBit Manage scenario is realistic and sufficiently specific. Then prepare the remaining cases using the same pattern, prioritizing a verified ignore case and an investigate case to test all three rubrics before developing the whole set.
