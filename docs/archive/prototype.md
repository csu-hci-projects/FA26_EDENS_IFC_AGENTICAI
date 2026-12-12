# Working method prototype

Run from the repository root with Python 3.10 or newer:

```sh
python3 -m backend.server
```

Open http://127.0.0.1:8000. No package installation, API key, or external service is required. Stop the server with Ctrl+C. Use `--port 8001` if the default port is occupied. Sessions persist in `results/prototype.sqlite3`; the browser remembers its current session. Refresh resumes at the current step. Start a new rehearsal from the completion or withdrawal screen.

## Mapping to the checkpoint paper

The implementation follows Method §§4.2–4.4 in CHI2026_ReeseE_CP2.pdf:

- One practice trial, excluded from summary measures.
- Twelve distinct experimental scenario IDs, six per condition, in two blocks.
- The same IFC fields, layout, and response options in both conditions. Only the agent condition receives the expandable trail.
- Three seeded incorrect final recommendations (indices 1, 4, and 8). Prepared findings and evidence remain unchanged.
- Four versions cross scenario-to-condition assignment with block order. Each scenario appears in each condition in two versions. Agent exposure alternates between one and two errors. Assign versions evenly across participants; 12 participants allow three per version.
- Timing starts after the scenario is painted and the server receives the visibility event. It stops when the server receives the decision. Confidence is collected afterward on an ordinal 1–5 scale.
- Six adapted NASA-TLX items after each block, rated 0–100 in increments of five. Performance is oriented from perfect (0) to failure (100). The export includes each item and an unweighted Raw TLX mean. The paper does not specify this scoring variant or confidence anchors; these are provisional implementation choices.
- Separate correctness and reliance measures, trail open/close events, session withdrawal, and local persistence.

## Materials and limits

This is a rehearsal, not a validated study instrument. All 12 cases and the practice case are fictional; they use three synthetic application contexts and illustrative snippets, not executable controlled codebases. Repeated vulnerability families intentionally exercise the workflow and should be replaced with diverse reviewed study cases. The outputs are prepared fixtures, not LLM-generated findings or a live agent. No actual CVEs or annotation files are bundled.

`data/study/demo_cases.json` holds editable materials. `scripts/create_demo_materials.py` rebuilds only the demo fixtures. The existing Pydantic vulnerability annotation model remains unchanged; prototype finding labels are display text rather than benchmark enum records.

Before a real study, replace fictional materials with selected CVEs, application context, reviewed recommendations, source references, and recorded agent investigations. Keep the two independent annotators' original labels intact. Compute agreement on matched CVE IDs and shared codebook fields; derive a separate adjudicated reference set after disagreements are reviewed. Annotation agreement does not itself establish an application's update/ignore/investigate answer.

Add the approved consent, instructions, and debriefing workflow and finalize confidence/TLX wording with the PI. The current welcome page explicitly identifies a rehearsal and is not a consent form. The checkpoint paper says N=12; older repository documents say 16. No sample-size cap is imposed here.

Timing includes server round-trip latency and time away from the tab, including reload gaps; it is suitable for rehearsal and needs protocol review before research collection. Events indicate disclosure opening, not proof that a participant read evidence. The case assignment is counterbalanced but order within each block is fixed. Sessions do not snapshot material files, so do not edit materials during an ongoing rehearsal.

This uses a standard-library Python HTTP server to keep first-run setup minimal. It is bound to loopback for local use, not public deployment. Export is available only after completion or withdrawal and contains answer keys; it is a researcher handoff. There is no researcher authentication, multi-device coordination, or live analysis pipeline.

## Export and verification

Download session JSON at completion or withdrawal. It contains raw responses (including a `practice` flag), confidence, durations, trail events, workload, and participant-condition summaries. Summary accuracy and acceptance/rejection rates exclude practice; missing denominators are null. A rejection of an incorrect recommendation is scored separately from whether the alternative decision is correct. Withdrawn records retain their status and must be reported separately.

```sh
python3 -m unittest discover -s backend/tests -v
node --check frontend/app.js
```

Tests exercise complete sessions across all four versions, balance, seeded errors, answer-key withholding, invalid transitions, persistence, and withdrawal. The existing untracked CI workflow expects a different FastAPI/npm stack and is not configured for this dependency-free prototype.

## Imported research annotations

The separate, read-only [annotation review](private-data.md) aligns real Reese/PI workbooks by CVE ID and reports field-level agreement. It is opt-in (`--research`), protected by a local access key, and uses Git-ignored, owner-only data. It does not replace the synthetic participant trials or promote annotations to response-answer keys.
