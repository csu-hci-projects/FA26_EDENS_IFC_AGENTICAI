# Six-case experiment protocol

This is the current protocol for new sessions. Historical documentation in
`docs/archive/` and existing saved sessions may describe the earlier within-subjects
or disjoint-pool between-subjects protocols. New sessions use
`six-case-shared-pool-v2`. No existing responses or annotation records are migrated or rewritten.

## Participants and allocation

The between-subjects study targets **24 completed participants**: **12 in T1**
and **12 in T2**. Each condition has V1, V2, V3, and V4, with **three participants
per version**. A participant completes only one condition and one version.

| Condition | V1 | V2 | V3 | V4 | Total |
| --- | --- | --- | --- | --- | --- |
| T1 — CVE-text-only | 3 | 3 | 3 | 3 | 12 |
| T2 — Agent recommended documentation trail | 3 | 3 | 3 | 3 | 12 |
| Total | 6 | 6 | 6 | 6 | 24 |

The protected recruitment view shows starts, active sessions, withdrawals, and
completions for each cell within the current design release and deployment mode.
Rehearsal sessions use a separate database from actual participants.

Existing test sessions can be excluded from the protected recruitment panel.
Exclusion removes them from counts and future version balancing, while retaining
logs and frozen assignments. **Reset counts** excludes all currently listed,
included sessions; **Restore selected** reverses exclusions. Refreshing only
reloads the view. Exports retain the exclusion flag and change history for
analysis filtering. See the [controls walkthrough](prototype-modes.md#removing-earlier-test-sessions-from-counts).

## Conditions and materials

Participants choose T1 (text) or T2 (prepared agent recommended documentation trail), then complete
one unscored practice task in the assigned interface and six scored cases.
Both conditions use the same twelve existing CVEs. A fixed pseudorandom shuffle
with release seed `56720261018` maps the material's ordered case IDs to A–L.
The four versions use this table identically in T1 and T2:

| Version | Cases presented | Correct recommendation | Incorrect recommendation |
| --- | --- | --- | --- |
| V1 | A–F | A, B, C | D, E, F |
| V2 | G–L | G, H, I | J, K, L |
| V3 | A–F | D, E, F | A, B, C |
| V4 | G–L | J, K, L | G, H, I |

Each version contains three incorrect recommendations. Each CVE appears twice
across versions within each condition, once correct and once incorrect. Cases
within a version are presented in a separately shuffled order per participant.
Errors select the existing authored `incorrect` recommendation; they do not
rewrite evidence or generate live model responses. Verified classifications and
scenario reference responses remain unchanged.

For each release and deployment, new starts first go to T2 until its included
active and completed count catches up with T1. This one-time catch-up is saved
in the database and survives restarts. Afterward, the server randomly chooses
among conditions with open spots; later imbalances do not restart catch-up.
In either phase, it randomly breaks ties among the least-filled available versions
in the assigned condition.
The assignment and reservation happen in one database transaction. Included
active and completed sessions occupy spots. A withdrawal or 90 minutes without
recorded activity releases the spot. Sessions count as complete after final
feedback is submitted. The app pauses new starts when all spots are occupied.
Presentation order is shuffled independently. The session freezes its shared
pools, version case lists, error patterns, trial plan, and case materials.
Changes to release constants or materials produce a new design hash.
Researcher-protected exports retain the assignments and mark the new assignment
method as `t2_catchup` during catch-up or `random_available_condition` afterward.

## Procedure

1. Use the [current consent form](consent/CS567-Class-Consent_RE.docx) and
   [consent procedure](signed-consent.md). Previously completed consents remain
   valid without being collected again. The app supplements consent with a
   voluntary-participation acknowledgment, programming experience, and prior
   security-course question. The server assigns a unique participant code and
   an available condition when the session starts.
2. Complete standardized fictional practice using the assigned interface.
3. Complete six cases. Start timing after rendering; stop on decision submission.
4. After each case, display the full original case above the questionnaire, with
   its submitted decision as read-only text, and collect confidence
   (1–5), main reason, information used (multiple selection), and AI influence
   (1–5). Both ratings use the same numbered radio-button layout. The case timer
   is stopped throughout this questionnaire. Its duration is stored separately.
   No correctness feedback appears between cases. T2 trails and explanations remain
   available during review; T1 still receives no trails. Review interactions are
   logged in the questionnaire phase and do not change the original timed
   trail-inspection flag or restart the case timer.
5. Complete one six-dimension workload questionnaire and optional final feedback.
   Completion explains the three seeded errors and prepared materials.
   Timing is recorded only for researcher analysis; participants see no timers,
   elapsed times, averages, or timing summaries during the study or at completion. The researcher can then debrief further.

Server timestamps determine recorded durations. Reopening a case does not reset
its timer: elapsed wall time, including time away from an unfinished case, is
included. Document interruptions externally; there is no manual interruption
pause control. Practice and questionnaire time are excluded from the cumulative
study time. Saved server durations are authoritative and are hidden from
participants. Refreshing or closing the page ends access to the current session
in that tab. Previously submitted responses remain saved.

## Interpretation and data

This is a between-subjects comparison using shared cases and identical version
assignments in both conditions. Enrollment includes a one-time T2 catch-up phase,
followed by random assignment among conditions with open spots. Account for this
allocation change when interpreting results. Uneven version completion may create case imbalance;
monitor completed sessions across all eight condition/version combinations. With
24 participants (12 per condition), treat it as exploratory; versions are balancing devices and
trial observations within participants are not independent participants.

Exports retain separate decision correctness and recommendation acceptance.
Rejecting an incorrect recommendation does not necessarily mean choosing the
correct response. Text sessions never receive trails. Trail interactions,
confidence, reasons, information used, influence, questionnaire durations,
workload, final feedback, and per-case decision times are saved locally.
New questionnaire responses record `rating_scale_max: 5`. Earlier six-case
responses without this field used a 1–7 scale for both ratings.

## Run and verify

Run `python3 run.py` as before. Restart an already-running server after updating
Python and reload the browser. New sessions use the new design; original saved
sessions remain readable and exportable through their session IDs under the
original protocol. Access keys and existing participant databases are unchanged.

Run `python3 -m unittest discover -s backend/tests -v`. New tests cover all eight
condition/version combinations, pool and error balance, persistence, timing
exclusions, survey validation, and withdrawal. Earlier protocol tests remain.
Browser rehearsal should use a separate temporary database.

## CVE assignment table

This mapping applies to the current selected material order. Synthetic demo
materials use their own IDs. The session export freezes the actual mapping.

| Position | Selected CVE | Versions |
| --- | --- | --- |
| A | CVE-2025-10303 | V1, V3 |
| B | CVE-2025-67637 | V1, V3 |
| C | CVE-2025-27018 | V1, V3 |
| D | CVE-2025-24457 | V1, V3 |
| E | CVE-2025-12955 | V1, V3 |
| F | CVE-2025-54078 | V1, V3 |
| G | CVE-2025-55295 | V2, V4 |
| H | CVE-2025-58159 | V2, V4 |
| I | CVE-2025-2109 | V2, V4 |
| J | CVE-2024-1211 | V2, V4 |
| K | CVE-2025-49575 | V2, V4 |
| L | CVE-2024-10628 | V2, V4 |

## Demo and experiment modes

The opening mode selector separates unrecorded feature exploration from the
recorded participant workflow. Demo mode supports switching cases and conditions
and trying evidence and decision controls; it creates no session or study log.
Experiment mode records participant ID, one condition, version, shuffled trial
order, practice, six scored decisions, interactions, post-case questionnaires,
workload, and feedback. Condition order is a single condition per participant;
only trial order varies within their version.

At completion or withdrawal, **Show session log** uses the existing researcher
key to display trial order, responses, timing, trail inspection, confidence,
and scoring, with the full recorded JSON available below. Correctness and seeded
error flags remain unavailable through participant session endpoints. The log
and recruitment counts require researcher authentication. See the
[demonstration walkthrough](prototype-modes.md).
