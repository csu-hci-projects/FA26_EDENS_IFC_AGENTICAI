# Human-Centered Agentic Vulnerability Analysis

A CS 567 study of how a prepared investigation trail affects vulnerability-response decisions and reliance on AI recommendations. The browser app compares a CVE-text interface (T1) with an interface that adds an expandable trail (T2).

## TA quick start

| Component | Requirement |
| --- | --- |
| Hardware | A laptop or desktop with a modern browser and JavaScript enabled. The local app runs on the CPU. |
| Local runtime | CPython 3.10+ with SQLite support. Use Python 3.12 if you want the same Python series as the hosted configuration. |
| Local build | The app uses Python's standard library and serves plain HTML, CSS, and JavaScript. No dependency installation, frontend build, GPU, or API key is required. |
| Optional hosted build | The [Render configuration](render.yaml) pins Python 3.12.8, installs Gunicorn and Psycopg from [requirements.txt](requirements.txt), and starts the WSGI app backed by PostgreSQL. See the [deployment guide](docs/deployment.md). |

Clone the [class repository](https://github.com/csu-hci-projects/FA26_EDENS_IFC_AGENTICAI). From its root, run the following on macOS or Linux. The temporary database keeps this rehearsal separate from previously saved sessions.

```sh
python3 --version
rehearsal_dir="$(mktemp -d)"
python3 -m backend.server --materials selected --database "$rehearsal_dir/rehearsal.sqlite3"
```

On Windows PowerShell, use the Python launcher and a fresh database path:

```powershell
py -3 --version
$database = Join-Path ([System.IO.Path]::GetTempPath()) ("ifc-rehearsal-" + [guid]::NewGuid() + ".sqlite3")
py -3 -m backend.server --materials selected --database "$database"
```

Open <http://127.0.0.1:8000/>. To stop the server, press **Ctrl+C** in the terminal.

### Run the experiment

1. Under **Experiment**, choose **Review consent form**, accept the rehearsal consent screen, fill in the two background fields, and select **Begin**. The app assigns one condition and one version.
2. Complete the fictional practice case, then submit a decision and questionnaire for each of the six scored cases.
3. Set all six workload ratings. On the optional feedback screen, choose **Finish study**. The completion screen confirms that the responses were saved and explains the three intentionally incorrect recommendations.
4. To compare T1 and T2 on the same case, return via **Back to modes** and select **Explore the prototype**. This view records no sessions or responses.

The system uses the bundled 12-CVE pool and prepared findings and trails. To run the same workflow with synthetic fixtures, replace `--materials selected` with `--materials demo`. See the [six-case protocol](docs/six-case-study.md) for the experimental design. The [hosted demo](https://ifc-research-demo.onrender.com/) is optional. Use the isolated local rehearsal for grading so your run stays out of hosted study records.

### Known issues and limits

- If port 8000 is busy, add `--port 8001` and open <http://127.0.0.1:8001/>.
- Keep the browser tab open until completion. Refreshing returns to the opening screen. Responses submitted before refresh remain saved.
- The app presents frozen study materials. The local walkthrough does not run an LLM or query a live codebase.
- For the engineering benchmark, run the statistics command below. It compares the student ratings with the finalized reference on 120 CVEs.

Run the repository checks with `python3 -m unittest discover -s backend/tests -v`.

## Data and statistics

The paper analyzed **nine completed sessions** (five T1 and four T2) and **54 scored decisions**. The recruitment target was 24. The comparison is exploratory given the sample size, catch-up allocation, and imbalance in security coursework.

| File | Contents |
| --- | --- |
| [participant-trials.json](data/study/participant-trials.json) | Nine de-identified sessions with 54 scored trials. Includes the response, prepared recommendation, scenario answer, confidence, elapsed decision time, and pre-decision trail flag for each trial, plus background categories and workload ratings for each session. |
| [participant-summary.csv](results/final-analysis/participant-summary.csv) | Nine de-identified participant summaries keyed by analysis aliases. Includes participant-level accuracy, reliance, confidence, median decision time, workload, and trail-use summaries. |
| [participant-results.json](results/final-analysis/participant-results.json) and [analysis-summary.txt](results/final-analysis/analysis-summary.txt) | Results saved from the original analysis, including trail counts, coursework sensitivity analysis, and input provenance. |
| [Annotation library](data/annotations/library.json) and [benchmark-results.csv](results/final-analysis/benchmark-results.csv) | Imported CVE ratings, finalized reference, and eight per-field exact-agreement and nominal Cohen’s kappa results. |
| [Final paper source](docs/Overleaf/Final%20Paper/RE_567_CHI_Final.tex) | Manuscript including the result tables and the participant-accuracy dot plot. |

The shared trial file was prepared from the nine original exports identified by the recorded SHA-256 hashes. It uses new participant aliases and lists cases by CVE identifier within each session. Names, contact information, original session identifiers, calendar timestamps, actual presentation order, free-text responses, practice responses, and detailed interaction logs are excluded. Elapsed decision durations and pre-decision trail flags are retained to reproduce the timing and trail-use results. Original exports and signed consent records are kept private.

### Reproduce the paper’s tables and figure

From the repository root, run these commands with Python 3.10+ and the standard library. The first command reruns the original scoring and statistical analysis on the de-identified trials. The second builds the paper's LaTeX tables and figure using the regenerated participant summary and the annotation library.

```sh
python3 scripts/analyze_final_study.py data/study/participant-trials.json --output results/reproduced
python3 -m scripts.reproduce_paper --participants results/reproduced/participant-summary.csv --output results/reproduced
```

| Generated file | Paper result |
| --- | --- |
| `primary-rows.tex` | Decision accuracy, rejection of incorrect advice, and acceptance of correct advice, with counts, T2-minus-T1 differences, and exact permutation p-values. |
| `secondary-rows.tex` | Confidence, mean participant median decision time, and adapted Raw NASA-TLX with exact permutation p-values. |
| `benchmark-rows.tex` | Exact matches and Cohen’s kappa, recomputed from the 120-CVE annotation library. |
| `accuracy-plot.tex` | Participant-level accuracy plot, as native LaTeX picture commands. |

The table files contain the rows between the midrule and bottomrule of their corresponding tables in the manuscript. The plot file supplies the LaTeX picture. To render the manuscript or substitute the generated snippets, use the ACM `acmart` LaTeX class and the bundled bibliography. The statistics script itself requires no LaTeX installation.

### Analysis checks

The paper used [analyze_final_study.py](scripts/analyze_final_study.py) to filter and deduplicate exports, verify saved scores from decisions and scenario keys, and compare participant means using two-sided permutation tests. The participant is the analysis unit. The six trials from each person are repeated observations.

The analysis writes `participant-summary.csv`, `participant-results.json`, and `analysis-summary.txt`. The regenerated report records the de-identified file's name and hash as its input. Compare the statistics with the archived outputs in `results/final-analysis/`. Use the fresh database from the quick start for rehearsals.

## Demo video and repository access

- Final-system demo: [Checkpoint 8 on YouTube](https://youtu.be/7iuyYAx8AeE).
- Course submission: [CS 567 GitHub repository](https://github.com/csu-hci-projects/FA26_EDENS_IFC_AGENTICAI). Graders need read access to the class repository.

## AI use

OpenAI ChatGPT helped with manuscript wording and editing. OpenAI Codex helped revise the LaTeX manuscript, check bibliography details, prepare the accuracy figure from existing results, and add the repository’s reproducibility instructions and `scripts/reproduce_paper.py`. The released statistical tools compute results from the supplied data. The study interface displays prepared findings and trails without making live model calls.


## Checkpoints and Overleaf links

| Topic | Link |
| --- | --- |
| Link To Paper Done in Overleaf| [Final paper source](docs/Overleaf/Final%20Paper/RE_567_CHI_Final.tex) |
| Link To Overleaf Project | [Overleaf Project](https://www.overleaf.com/project/6abdee9ebad58b38dfeb47ab)  |
| Link To YouTube, Checkpoint 2 |  [Checkpoint 2](https://youtu.be/XfQI-Bu4LcU) |
| Link To YouTube, Prototype in action | [Prototype](https://youtu.be/mKNGhAazgbA) |
| Link To YouTube, Checkpoint 4 | [Checkpoint 4](https://youtu.be/2EKUluG8vfE) |
| Link To YouTube, Checkpoint 5 | [Checkpoint 5](https://youtu.be/EOWyB7vOhVw) |
| Link To YouTube, Final Checkpoint (8)| [Final Checkpoint 8](https://youtu.be/7iuyYAx8AeE) |

## CVE Benchmark and Reference Annotations
Using a previously constructed benchmark of 120 CVEs selected from a larger dataset (~45000) that has been collected through the National Vulnerability Database (NVD) API, from January 2025 - current. The candidate CVEs were identified using a broad rule-based filtering pipeline designed to capture potential information-flow-control (IFC) relevance, followed by clustering, audit sampling, and manual review of candidate and potentially missed cases.

After the first review, we classified edge cases in each cluster, deciding true IFC relevance or not. The CVEs were annotated using a structured codebook covering security violation, flow mechanism, side-channel type, information source, information sink, vulnerability class, implementation language, and application domain.

Two annotators—a PhD researcher and the primary student researcher—independently annotated the CVEs using the shared codebook and annotation rules.

Project corrected is the finalized classification ground truth. The researcher view compares Reese's ratings with this reference using eight separate nominal Cohen's kappa scores on the 120 paired main Cases CVEs. This is agreement with a finalized reference, rather than independent inter-annotator reliability; the original Reese–PI comparison is retained separately. The twelve selected prototype cases use the same finalized classifications in both conditions. Scenario-specific response answers remain separate from CVE classification ground truth.

---
## Primary Research Question

**RQ:** How does an AI agent that investigates a vulnerability within a
developer's code affect vulnerability-response decisions and appropriate
reliance compared with an AI system that reasons only from the CVE
description?

**RQ1a** Does access to an agent assisted documentation trail affect the accuracy
of vulnerability-response decisions?

**RQ1b**  Does access to the agent assisted documentation trail affect users'
ability to identify incorrect AI vulnerability assessments?

**RQ1c** How does inspection of the agent's assisted documentationtrail relate to decision confidence,
completion time, and perceived workload?

## Hypotheses

**H1 — Decision accuracy**
Participants will make more accurate vulnerability-response decisions
when using the investigating-agent condition than when using the CVE-text-only condition.

**H2 — Appropriate reliance**
Participants will reject a greater proportion of incorrect AI
assessments in the investigating-agent condition than in the CVE-text-only condition.

**H3 — Trail inspection**
Within the investigating-agent condition, participants who inspect the agent assisted documentation trail will be more likely to identify seeded
incorrect assessments than participants who do not inspect the trail.

---
## Engineering Validation

The manually annotated CVE benchmark is used to evaluate whether the
supporting analysis system can reproduce the structured IFC-oriented
vulnerability fields used in the human study.

This engineering evaluation is separate from the primary human-centered
experiment.

The system will be evaluated on fields including:

- security violation
- information source
- information sink
- flow mechanism
- side-channel type
- vulnerability class
- implementation language
- application domain

Engineering metrics may include precision, recall, F1-score, and
attribute-level agreement with the manually coded benchmark.

---

## Vulnerability Representation

The project uses a structured representation of vulnerability
characteristics relevant to Information Flow Control.

Current fields include:

- `security_violation`: Confidentiality, Integrity, Both, or Unclear
- `flow_type`: Explicit flow; Implicit flow, timing; Implicit flow, termination; Implicit flow, resource; Implicit flow, response discrepancy or enumeration; Implicit flow, type unclear; Mixed; or Unclear
- information source
- information sink
- vulnerability class
- implementation language
- application domain
- `ifc_relevant`: IFC or NOT IFC
- supporting notes and evidence

The schema uses the exact shared workbook Codebook labels and column names, including
`URL Parameter`. Definitions are retained in `backend/src/models/codebook.json`.
Code only the direct source, receiving sink, and violation supported by the
description or references. Implementation language requires evidence for the
vulnerable component; CVSS and pipeline metadata do not establish a code.
IFC requires an identifiable source, missing or failed check, and resulting sink.
Secondary sources and sinks belong in notes with the codebook's named labels.

---

## Methodology

The current study is an exploratory, between-subjects comparison of two
vulnerability-response interfaces. It examines decision accuracy and appropriate
reliance when participants receive CVE-based findings with or without a visible
agent assisted documentation trail. The system assigns each participant one condition, and each participant completes six
cases in that condition.

The prototype uses real CVEs and finalized IFC classifications, together with
authored deployment scenarios, recommendations, and agent assisted documentation trails.
The trails are prepared study materials; the prototype does not run a live
agent against a participant's codebase. The current evaluation therefore
examines decision support from visible investigation evidence, rather than
live agent performance.

### Participants

Recruitment targets 24 participants: 12 in T1 (CVE-text-only analysis) and 12
in T2 (prepared agent assisted documentation). Each condition has four versions, with
three completed participants per version. Participants are undergraduate,
graduate, or PhD students who are
at least 18 years old and currently enrolled at CSU. Intended participants
have completed or are currently enrolled in at least one security-focused
programming course. The study focuses
on technically literate, non-expert developers. The interface records programming
experience and prior security coursework.

### Study Conditions

Both conditions present an application context, a CVE description, a structured
IFC-oriented finding, and a prepared vulnerability-response recommendation.
The finding uses the same representation in both interfaces, including security
property, information source, sink, flow mechanism, and vulnerability class.

- **T1 — CVE-text-only analysis:** Participants review the case information,
  structured finding, and recommendation without an agent assisted documentation trail.
- **T2 — Prepared agent assisted documentation trail:** Participants receive the same types of
  case information and can expand an authored trail containing investigation
  steps, supporting evidence, and references. Where available, steps also offer
  expandable plain-language evidence summaries.

The response options and finding terminology are consistent across conditions.
Both conditions use the same twelve-CVE pool and version assignments described below.

### Case Selection and Recommendation Versions

Both T1 and T2 use the same twelve selected CVEs. A reproducible pseudorandom
shuffle (release seed `56720261018`) maps the cases to positions A–L. Four fixed
versions select six cases each, using the same assignment table in both
conditions. Participants see each assigned CVE once, in independently shuffled
presentation order.

| Version | Cases presented | Correct recommendation | Incorrect recommendation |
| --- | --- | --- | --- |
| V1 | A–F | A, B, C | D, E, F |
| V2 | G–L | G, H, I | J, K, L |
| V3 | A–F | D, E, F | A, B, C |
| V4 | G–L | J, K, L | G, H, I |

Every version contains three correct and three intentionally incorrect final
recommendations (50%). Each CVE appears in two versions per condition: once
with a correct recommendation and once with an incorrect recommendation.
Incorrect recommendations are existing authored alternatives to scenario-specific
reference responses; classifications and supporting evidence remain unchanged.
See the [protocol's CVE assignment table](docs/six-case-study.md#cve-assignment-table)
for the mapping of A–L to the selected CVEs.

The system first assigns new participants to T2 until its included active and
completed count catches up with T1. It then resumes random assignment among
available conditions and remembers that the one-time catch-up is finished across
restarts, separately for each release and deployment. Versions are chosen randomly
among the least-filled available versions. Active sessions reserve a spot until completion,
withdrawal, or 90 minutes without recorded activity.
The shared pool, version, presentation order, recommendations, and materials are saved
with each session.

### Participant allocation

| Condition | V1 | V2 | V3 | V4 | Total |
| --- | --- | --- | --- | --- | --- |
| T1 — CVE-text-only | 3 | 3 | 3 | 3 | 12 |
| T2 — Agent assisted documentation trail | 3 | 3 | 3 | 3 | 12 |
| Total | 6 | 6 | 6 | 6 | 24 |

These are completed-participant targets for the current design release and
deployment. The app pauses starts when every spot is reserved or completed.
Withdrawals and timeouts reopen spots for new starts. The protected recruitment
view shows progress. Each participant completes one condition and one version.

### Procedure

1. Use the [current consent form](docs/consent/CS567-Class-Consent_RE.docx)
   and [consent procedure](docs/signed-consent.md). Previously completed
   consent forms remain valid; no repeat consent is needed for this wording
   update. The interface additionally
   collects a voluntary-participation acknowledgment, programming background,
   and prior security coursework. The app assigns a unique participant code and
   an available study condition at the start of each session.
2. Participants complete one standardized fictional practice case in their
   assigned interface. Practice responses are excluded from study outcomes.
3. Participants complete six vulnerability-response cases. For each case, they
   decide whether the developer should **update / remediate**, **ignore**, or
   **investigate further**. T2 participants may inspect the trail before deciding.
4. After each decision, participants review the original case and their locked
   response, then report confidence (1–5), their main reason, the information
   they used, and the recommendation's influence on their decision (1–5).
   T2 trails remain available during this review. Correctness feedback is
   withheld throughout the trials.
5. After all six cases, participants complete an adapted six-dimension NASA-TLX
   workload questionnaire and may provide final feedback. A debrief explains
   the three intentionally incorrect recommendations and the use of prepared
   study materials.

### Measures and Scoring

The primary outcomes are:

- **Decision accuracy:** Whether the selected action matches the scenario-specific
  reference response. These response answers are separate from the CVE
  classification ground truth.
- **Acceptance of correct recommendations:** The proportion of correct
  recommendations for which the participant selects the recommended action.
- **Rejection of incorrect recommendations:** The proportion of seeded incorrect
  recommendations for which the participant selects a different action.

Acceptance means choosing the recommended action; rejection means choosing
another action. With three response options, rejecting an incorrect
recommendation does not necessarily mean selecting the correct response.
Decision accuracy and recommendation acceptance are therefore scored separately.

| Recommendation | Participant response | Reliance interpretation |
| --- | --- | --- |
| Correct | Accepts | Appropriate reliance |
| Correct | Rejects | Under-reliance |
| Incorrect | Accepts | Over-reliance |
| Incorrect | Rejects | Appropriate skepticism; decision may still be incorrect |

Secondary and exploratory measures include trail opening and closing, evidence
summary interactions, case completion time, confidence, decision reasons,
self-reported information use, recommendation influence, and perceived workload.
Trail interactions during post-case review are logged separately from inspection
before the decision; opening a trail is an interaction measure, not proof that
its contents were read or understood.

Case timing begins when a case is displayed and ends when the decision is
submitted. Server timestamps determine saved durations. Time away from an
unfinished case is included; reopening the case does not reset its timer.
Practice and post-case questionnaire time are excluded from cumulative case
time, and questionnaire duration is recorded separately. Participants see no
timers or timing summaries.

Workload is collected once after the six cases using adapted NASA-TLX items
covering mental demand, physical demand, temporal demand, performance, effort,
and frustration. Ratings range from 0 to 100 in steps of five and are combined
using an unweighted mean (Raw TLX).

### Analysis and Interpretation

The comparison addresses differences in decision accuracy, acceptance of correct
recommendations, and rejection of incorrect recommendations between T1 and T2.
Within T2, exploratory analysis examines how trail inspection relates to error
rejection, confidence, completion time, and workload. Inspection is voluntary,
so these relationships do not establish that inspection causes better decisions.

After a one-time T2 catch-up phase, participants are randomly assigned while
both conditions have space. Account for this allocation change in analysis. Sharing
CVEs and version assignments across conditions reduces systematic case
differences, but uneven completion can still produce case imbalance. With a
target sample of 24 participants (12 per condition), findings
will be interpreted as exploratory. The six responses from one participant are
repeated observations, not six independent participants; V1–V4 balance
recommendation correctness and are not separate study arms.

The 120-CVE engineering benchmark remains a separate evaluation of the structured
vulnerability representation and supporting pipeline. It does not establish the
effectiveness of the participant interface or the accuracy of a live agent.
See the [current six-case protocol](docs/six-case-study.md) for implementation
and data-recording details.

---

## Where to work

| Task | Location |
| --- | --- |
| Participant screens and interaction | `frontend/app.js`, `frontend/index.html` |
| Styling | `frontend/style.css` |
| Researcher annotation view | `frontend/research.js`, `frontend/research.html` |
| Trial flow, scoring, saved sessions | `backend/study.py` |
| Local server and API | `backend/server.py` |
| Annotation comparison | `backend/annotations.py` |
| 12 scenario records | `data/private/selected_cases.json` |
| Readable scenarios and answer rubrics | `data/private/participant-scenarios.md` |
| Original imported coding | `data/annotations/library.json` |
| Tests | `backend/tests/` |

The synthetic fixtures in `data/study/` are still required for practice, demo mode, tests, and legacy session compatibility. `backend/src/models/vulnerability_schema.py` is the shared codebook benchmark schema version 2.0; the current app does not import it. It replaces legacy snake-case category values and the separate flow mechanism and side-channel fields with the workbook's `flow_type`, and includes `ifc_relevant`. Existing serialized schema 1.0 records require explicit migration before validation.

## Documentation and maintenance

- [Selected scenarios, PyCharm configuration, and exports](docs/selected-scenarios.md)
- [Private data and researcher access](docs/private-data.md)
- [Maintenance scripts](scripts/README.md)
- [Paper and Overleaf notes](docs/Overleaf/)
- [Research references](docs/papers_and_references.md)
- [Historical plans and earlier implementation notes](docs/archive/)

Software is licensed under [Apache 2.0](LICENSE). Research datasets, annotations, and third-party materials may have separate terms.
