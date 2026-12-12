# Run the selected twelve-scenario prototype

From the repository root:

```sh
python3 -m backend.server --research --materials selected
```

Open http://127.0.0.1:8000/. In PyCharm, create a Python run configuration with module name `backend.server`, parameters `--research --materials selected`, and working directory set to this repository. Stop the previous server before restarting after Python changes. Reload the browser after frontend changes. The default `--materials auto` also loads the selected set when its private file exists; `--materials demo` explicitly loads the original synthetic set.

The selected dataset is `data/private/selected_cases.json`; the readable researcher copy is `data/private/participant-scenarios.md`. Both are ignored by Git and have owner-only file permissions. The server does not serve these files. Original Excel workbooks and verified IFC labels were not edited. Only selected Cases provenance is used, with no supplemental R20 observations in the scenario release.

New sessions use the [six-case between-subjects protocol](six-case-study.md):
participants select T1 (text only) or T2 (trail), complete practice in that
interface, and complete six cases from their assigned version. Recruitment
targets 24 completed participants: 12 per condition, with three per version
(V1–V4) in each condition.
Both conditions share all twelve CVEs and the same V1–V4 table: V1/V3 use
A–F with opposite recommendation correctness; V2/V4 use G–L with opposite
correctness. A seeded shuffle fixes the A–L mapping. Each version contains
three seeded incorrect recommendations. The app
assigns a least-used version randomly, shuffles case order, and freezes those
assignments with the session. Every case is followed by a timed-separately
questionnaire, followed by one workload questionnaire, optional final feedback,
and a debrief. Existing saved sessions retain their original protocol and frozen assignments.

CVE descriptions come from the selected Cases records; IFC labels use the finalized Project corrected ground truth. Deployment contexts, inspection records and trail explanations are authored scenario fixtures. Statements such as “fix verified in the artifact” are stipulated facts inside these fictional deployments, not claims that a production system was inspected. These prepared trails are not live agent executions or complete pinned source bundles for every CVE. Answer rubrics are new scenario-specific answers, separate from the previously verified IFC coding. This release supports local rehearsal/piloting and protected recruitment counts; the researcher manages recruitment and completion targets. The start screen records a voluntary-participation acknowledgment and background questions; researchers use the [current consent form](consent/CS567-Class-Consent_RE.docx) and [consent procedure](signed-consent.md). Previously completed consent forms remain valid.

A session saves a fixed copy of its materials and their SHA-256 digest. Editing the material file and restarting creates a new release hash for new sessions; old sessions retain their original evidence and scoring. Export records include the material release/hash, decisions, timing, trail events, confidence, workload, and scoring, excluding practice from summary measures. Full authoring materials are not exported.

At completion or withdrawal, enter the local key from `data/private/research-access.key` to show the recorded session log or download the scored JSON. The opening mode selector also offers unrecorded demo exploration and protected recruitment counts. See [the demonstration walkthrough](prototype-modes.md). Start with `--research` to enable this. Keys are not embedded in frontend code or stored in browser storage. Do not share the key with participants. All data stays local. Owner-only permissions protect against other standard operating-system accounts, not someone using your unlocked account or an administrator.

Validation: `python3 -m unittest discover -s backend/tests -v`. Private-set tests run when the selected materials exist locally; shared tests remain runnable without private files. Use a separate database for browser smoke sessions.

## Finalized classification reference

Release `selected-12-v4-finalized-classifications` uses Project corrected as
classification ground truth for all twelve structured findings and their
source-to-sink traces. The 120-CVE reference is retained privately in
`data/annotations/finalized-classifications.json`; its digest is recorded in
the release and each selected case. The researcher kappa compares Reese to
Project corrected. Original PI ratings are retained separately, and the Random
20 calibration exercise remains excluded.

`data/private/finalized-methodology.md` lists the twelve cases and their eight
finalized fields, expected deployment responses, and per-field kappa values.
Run `python3 scripts/finalize_study_classifications.py` after refreshing the
aligned classifications. This updates selected materials and selection packets.
Deployment response rubrics and seeded errors retain their scenario meanings.
Restart the server and start a new session to use the new release; existing
sessions retain their frozen materials.

## Earlier CVSS release

Release `selected-12-v2-cvss` adds published CVSS v3.1 base scores to all twelve CVEs in both conditions. CNA metrics are preferred; Airflow and Jenkins use CISA ADP metrics because their CNA containers do not provide a CVSS v3.1 metric. Provider, vector, retrieval timestamp, source URL, and source-record hash are saved in each case. Public CVE record snapshots and the reusable metadata map are retained privately in `data/private/cvss-evidence/` and `data/private/cvss-metadata.json`. IFC labels and response rubrics are unchanged. Existing sessions retain their original material snapshot; start a new session to use scores. Synthetic practice has no published CVSS score.

## Evidence explanations

Release `selected-12-v3-summaries` adds an optional plain-language summary to the final evidence-assessment step in each agent recommended documentation trail, including practice. Summaries are prepared explanations of the same scenario evidence, not live model responses or answer-key feedback. The text-only condition receives neither trails nor summaries. Opening and closing explanations records `kind: evidence_summary`, case ID, step, phase, cursor, event, and timestamp in session exports. Decision timing continues while reading. Summary text is frozen with each session; start a new session to use this release. The additional assistance is part of the agent-condition interface and should be described in the study method.
