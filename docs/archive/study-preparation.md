# Prepare the human-study materials

Start with `data/private/preparation/README.md` and the qBit Manage worked example. Preparation files stay in the Git-ignored, owner-only private directory. They are not served by the current web app.

The current participant app still uses synthetic demo trials. These preparation tools do not activate real cases. Activation requires a private-material loader, reviewed rubrics, and session-level material versioning; those are not yet implemented. Do not copy unfinished candidate files over demo_cases.json.

## 1. Collect reproducible evidence

For each CVE, record the public advisory URL and retrieval date, retain a local advisory copy, and pin upstream code to a full commit SHA. A tag such as v4.5.3 is a lookup aid, not the final pin. Keep an affected and fixed revision where available. Save dependencies/lockfiles and relevant route, input, authorization, sink, and patch locations.

For a real deployment, collect a redacted configuration snapshot and document how its deployed build and access conditions were verified. For a hypothetical study deployment, explicitly label authored configuration facts as scenario premises. Never describe invented deployment details as observations. A source archive alone does not establish deployed version, runtime reachability, user permissions, or exploitability.

Review code as data first. If runtime validation is needed, use an isolated disposable environment, synthetic inputs and dummy secrets, and record the validation procedure and limitations. The worked example has not executed upstream code.

`python3 scripts/collect_qbit_evidence.py` collected the worked example. It refuses to overwrite an existing evidence manifest. It uses curl with certificate validation; no Python package installation is needed. Do not rerun to refresh the same study packet: create a new revision if sources need updating.

## 2. Write the scenario and answer rubric

Use `material.json` for participant material and `rubric.md` for the researcher-only rationale. Keep the CVE description separate from the local application facts. Cite each decisive fact to a frozen evidence item or an explicitly authored scenario premise.

Define response categories before reviewing cases:

- Update/remediate: evidence establishes an applicable exposure; adequate mitigation also counts as remediation.
- Ignore: close this particular alert because its relevant conditions are absent or the vulnerability has been remediated. This does not mean the entire application is safe.
- Investigate further: identify a missing fact that could change the response and the specific next check needed. Do not reward investigate when enough evidence already establishes the exposure.

For each case, explain why the selected choice is defensible and why the alternatives are weaker. If two choices are reasonable, revise the material or change scoring to allow multiple accepted answers. The current demo assumes exactly one answer.

Balance is a study-design target, not a reason to distort evidence. Reassign or replace a case if review does not support its proposed answer. Recheck the intended 4 update / 4 ignore / 4 investigate mix, two of each per six-case half, and three seeded errors after any change.

Do not confuse human codebook labels with AI outputs. Preserve original annotator values. Any new source-code-based analysis needs its own provenance. A hand-written trail must be called prepared evidence; a recorded agent investigation must retain its actual model/version, prompt, input hashes, tool calls and outputs. If the study claims a CVE-only model baseline, its generation inputs must actually exclude code evidence. Match presentation and task details without misdescribing how the outputs were produced.

## 3. Independent review and adjudication

Freeze the review packet first. Give each reviewer the same scenario, advisory, code evidence, and response definitions. Omit the proposed answer, seeded-error assignment, AI final recommendation, and the other review. A maintainer advisory may itself recommend an upgrade; independence means reviewers make their own scenario-specific judgment, not that source advice is hidden.

Each reviewer fills their own JSON form with packet revision/hash, decision, rationale, evidence references, alternatives rejected, and ambiguity/missing-evidence concerns. Record whether they already knew the proposed answer. Since Reese helped design the scenario, Reese should not be represented as blinded to the intended answer. Where possible, ask an additional qualified person unfamiliar with the intended answers to review difficult cases. Do not invent a third review.

After both reviews are complete, compare them. For a disagreement, record both initial judgments, examine decisive evidence, and write the joint resolution in adjudication.json. Agreement without adequate evidence is not enough. If resolving the disagreement changes the material, increment the packet revision and repeat review of the changed packet. Keep the original independent reviews as records; do not edit them to manufacture agreement.

Existing Cohen's kappa on annotation fields is separate from agreement on response rubrics. Do not substitute the earlier kappa result for this review.

The tool does not authenticate signatures or enforce investigator independence. The forms document the human process. Sharing with the PI remains manual; no message or file has been sent.

## 4. Pilot in two stages

First, run a researcher-only technical rehearsal. Check all four versions: one practice case excluded from analysis, 12 unique scored CVEs, 6/6 conditions, exactly 3 incorrect recommendations, correct placement of confidence and workload forms, timing, trail-event logging, reload behavior, withdrawal, and export. Refreshes/time away currently count toward elapsed time; settle this rule before collection. Verify that the client never receives ground truth or seeded flags during trials.

Then arrange a small formative pilot, for example 3–5 people with the intended background, with the PI under the applicable study approval/consent procedure. This number is a practical suggestion, not a statistical power claim. Keep pilot data separate from the main study. Use tester codes, approved instructions and any required debriefing for intentionally incorrect recommendations.

Observe whether terminology is understood, cases are answerable from the displayed information, the trail is usable, time fits the session, and recommendation errors are plausible. Ask for feedback after the timed trials or in a separately designated think-aloud session; think-aloud changes completion time and should not be mixed with silent timing measures.

Record issues in each case's pilot-notes.md. If everyone answers instantly, nobody can identify the answer, or everyone chooses investigate, inspect ambiguity and difficulty rather than interpreting the pilot as a hypothesis test. With 3–5 people, percentages and significance tests do not establish the study's treatment effect.

Agree the pilot exit criteria with the PI before running it. A practical draft is: no lost/misassigned records or answer leaks; no unresolved material ambiguity; all response rubrics defensible; session duration acceptable; error manipulation understood by the researchers and consistent with the protocol. Revise, re-review changed cases, and freeze the final material revision before main-study use.

## Useful commands from PyCharm's terminal

Initialize missing private templates (preserves existing files):

```sh
python3 scripts/prepare_study.py init
```

Verify downloaded evidence and review-packet hashes:

```sh
python3 scripts/prepare_study.py check
```

This is an integrity check, not approval or study readiness certification. Zero evidence files for a case means evidence collection is still pending.

Run existing software tests:

```sh
python3 -m unittest discover -s backend/tests -v
```

Rehearse the existing synthetic UI with a separate database:

```sh
python3 -m backend.server --database results/technical-rehearsal.sqlite3 --port 8001
```

Open http://127.0.0.1:8001. This command still loads synthetic demo cases. Real case activation remains a subsequent implementation step after review; changing the database name does not change the materials.

## What a frozen release must contain

A release manifest should identify the exact 12 cases and practice case, reviewed material/rubric hashes, condition assignment, seeded-error mapping, model/prompt provenance, scoring version, and pilot revision. Store that release ID in every session and export, and never edit files under an active release. Runtime sessions currently do not snapshot material versions, so that must be implemented before real collection. Freeze the prepared outputs; do not regenerate live recommendations during the study unless that variability is intentionally part of the design.

Choosing three controlled codebases or multiple authentic upstream projects is still an apparatus decision. The worked example uses authentic frozen upstream code plus a hypothetical deployment vignette. A CVE-inspired reimplementation would need to be labeled and described differently in the paper.
