# Demonstrating both prototype modes

Run `python3 run.py` with the private selected materials available. For a
rehearsal, use a separate temporary database so demonstration sessions cannot
affect participant allocation or recruitment counts:

```sh
python3 -m backend.server --research --materials selected --database /tmp/ifc-demo.sqlite3
```

Without private materials, replace `selected` with `demo` to use synthetic cases.
The material setting selects the dataset; the opening UI selects the interaction
mode. For hosted demonstrations, retain `APP_MODE=demo` and a demo database.

## 1. Demo mode: features without an experiment

1. Open the prototype and choose **Explore the prototype**.
2. Select a case and T1. Show its application context, CVE description, CVSS
   where available, structured IFC finding, recommendation, and response controls.
3. Select T2 for the same case. Expand the agent recommended documentation trail, inspect the
   evidence and references, and expand a plain-language evidence summary where
   available. Explain that these are prepared materials, not live agent output.
4. Try a response and switch cases. No participant ID, session, timer, response
   record, interaction log, or version assignment is created by this mode.
5. Choose **Back to modes**.

This feature demonstration is for the project presentation. Actual participants
should follow the experiment procedure and its fictional practice task, without
previewing scored study cases in the feature explorer.

## 2. Experiment mode: participant workflow

1. Choose **Review consent form** to read the [current form](consent/CS567-Class-Consent_RE.docx).
   When signed consent is enabled, submit the consent decision, then choose
   **Open the study**. Otherwise, use the online consent buttons. Acknowledge
   voluntary participation and enter background information. Existing consent
   remains valid; the wording update does not require a new signature. The app
   assigns an available condition and a participant code and displays them on
   the practice screen.
2. Complete the fictional practice task and questionnaire.
3. Complete all six trials and their questionnaires. Each decision locks on
   submission. T2 permits trail and evidence-summary inspection; T1 does not.
4. Complete workload ratings and final feedback. Show the completion debrief.
5. Participants see a saved-response confirmation and the completion debrief,
   with no results or export controls. Return to **Back to modes**, expand
   **Researcher results and recruitment**, enter the researcher key, and choose
   **View / refresh counts**. Choose **View results** beside a completed or
   withdrawn session to see its participant code, condition, version, actual trial order,
   decisions, recommendations, seeded errors, accuracy, times, trail openings,
   and confidence. Expand **Full recorded JSON** to show interaction timestamps,
   questionnaire answers and durations, workload, feedback, and scored summaries.
   **Download session JSON** exports the same record. The key is required and
   is not saved in browser storage. Choose **Lock researcher access** before
   handing the device to a participant; locking or refreshing removes the
   unlocked results and requires the key again.
6. Use **Demo** to inspect both interfaces. Each experiment participant
   receives one condition in this between-subjects study.

Keep the study tab open until the session is complete. Refreshing returns to the
opening screen. Responses already submitted remain saved.
Participant screens show no elapsed times or correctness feedback during trials.
Completed and withdrawn participant API responses omit timing and result records;
scored logs and downloads always require the researcher key, including on refresh.

## Recruitment and the 24-participant plan

| Condition | V1 | V2 | V3 | V4 | Total |
| --- | --- | --- | --- | --- | --- |
| T1 — CVE-text-only | 3 | 3 | 3 | 3 | 12 |
| T2 — Agent recommended documentation trail | 3 | 3 | 3 | 3 | 12 |
| Total | 6 | 6 | 6 | 6 | 24 |

Both conditions share twelve CVEs. V1/V3 use A–F, and V2/V4 use G–L, with
opposite recommendation correctness. Each version contains three correct and
three seeded incorrect recommendations; every participant sees six scored CVEs.

On the opening screen, expand **Researcher results and recruitment**, enter the
key, and choose **View / refresh counts**. Counts show completions, active sessions,
withdrawals, and starts for the current design release and deployment mode.
The app assigns open spots up to three per condition and version. Active
sessions reserve spots. A withdrawal or 90 minutes without recorded activity
reopens a spot. Keep rehearsal records in a separate database from participant data.

### Removing earlier test sessions from counts

The protected recruitment panel lists sessions for the current release and
deployment, with participant code, start time, condition, version, phase, and
count status. Select earlier tests and choose **Exclude selected**. They stop
contributing to completions, starts, active/withdrawn counts, and future version
allocation. Select excluded rows and choose **Restore selected** to undo this.

**Reset counts** excludes every currently listed, included session. It preserves
all session logs and assignments. Sessions started afterward count normally.
**View / refresh counts** only fetches the latest counts; it does not reset them.
Exclusion is retained across server restarts and participant completion.
Exports retain `recruitment_excluded` and a timestamped `recruitment_history`;
omit excluded records when analyzing participant results. Nothing is permanently
deleted. These controls require the researcher key on both local and hosted apps.
