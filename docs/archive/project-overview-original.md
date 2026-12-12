#### Link To Paper Done in Overleaf [RE_Overleaf.pdf](https://github.com/BusterShrugz/IFC_AGENTIC_VULNERABILITY_ANALYSIS/blob/main/docs/Overleaf/CHI2026_ReeseE.pdf)  
#### Link To Overleaf Project [Overleaf Project](https://www.overleaf.com/project/6abdee9ebad58b38dfeb47ab)  
#### Link To YouTube, Checkpoint 2 [Checkpoint 2]()  

# Human-Centered Agentic Vulnerability Analysis

This research project investigates how an AI agent that actively
investigates IFC related vulnerabilities in source code affects human
vulnerability-response decisions and reliance on automated security
analysis.

The study compares two conditions:

1. CVE-text-only analysis
2. Agentic code investigation with a visible investigation trail

Both conditions present the same IFC-oriented finding structure:
security property, information source, sink, flow mechanism, and
vulnerability class.

The primary research question is whether agentic investigation improves
decision accuracy and helps users appropriately reject incorrect AI
verdicts.

An existing set of 120 manually annotated CVEs is used as
an engineering benchmark for validating the structured vulnerability
representation and supporting pipeline.

---

## CVE Benchmark and Reference Annotations
Using a previously constructed benchmark of 120 CVEs selected from a larger dataset (~45000) that has been collected through the National Vulnerability Database (NVD) API, from January 2025 - current. The candidate CVEs were identified using a broad rule-based filtering pipeline designed to capture potential information-flow-control (IFC) relevance, followed by clustering, audit sampling, and manual review of candidate and potentially missed cases.  

After the first review, we classified edge cases in each cluster, deciding true IFC relevance or not. The CVEs were annotated using a structured codebook covering security violation, flow mechanism, side-channel type, information source, information sink, vulnerability class, implementation language, and application domain.  

Two annotators—a PhD researcher and the primary student researcher—independently annotated the CVEs using the shared codebook and annotation rules.    

Our inter-annotator agreement was measured using Cohen’s kappa, with an agreement score of approximately κ = 0.90, indicating a high level of agreement between our annotation.

---
## Primary Research Question

**RQ:** How does an AI agent that investigates a vulnerability within a
developer's code affect vulnerability-response decisions and appropriate
reliance compared with an AI system that reasons only from the CVE
description?

**RQ1a** Does access to an agentic investigation trail affect the accuracy 
of vulnerability-response decisions? 

**RQ1b**  Does access to the investigation trail affect users' 
ability to identify incorrect AI vulnerability assessments?

**RQ1c** How does inspection of the agent's investigation trail relate to decision confidence, 
completion time, and perceived workload?

## Hypotheses

**H1 — Decision accuracy**  
Participants will make more accurate vulnerability-response decisions 
when using the investigating-agent condition than when using the CVE-text-only condition.

**H2 — Appropriate reliance**  
Participants will reject a greater proportion of incorrect AI 
assessments in the investigating-agent condition than in the CVE-text-only condition.

**H3 — Trail inspection**  
Within the investigating-agent condition, participants who inspect the investigation trail will be more likely to identify seeded 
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

- confidentiality, integrity, both, or unclear security violation
- explicit, implicit, mixed, or unclear flow mechanism
- side-channel type
- information source
- information sink
- vulnerability class
- implementation language
- application domain
- supporting notes and evidence

The taxonomy is derived from the codebook used during manual CVE
annotation.
The system will characterize vulnerabilities using structured IFC-relevant attributes including:

---

## Experimental Design And Human Study

The main study investigates whether an AI agent that actively examines
code and vulnerability evidence changes how users make vulnerability
response decisions.

### Condition A — CVE-Text-Only Analysis

The system receives the CVE description and produces the same structured IFC-oriented finding:

E.X  
Security property: Confidentiality  
Source: HTTP request parameter  
Sink: Database query  
Flow mechanism: Explicit  
Vulnerability class: SQL injection  

Recommendation:  
- Investigate  
- Update  
- Ignore

### Condition B — Investigating Agent

The participant receives the same structured finding, but the AI additionally investigates 
the supplied codebase and exposes an investigation trail such as:

E.X
1. Identified dependency foo-lib 2.3.1
2. CVE-2025-XXXX affects versions <= 2.4
3. Located imports in DatabaseService.java
4. Located vulnerable call at line 83
5. Traced request parameter into affected function
6. Confirmed execution path is reachable
7. Compared upstream patch
8. Produced vulnerability assessment

The output categories, terminology, task, and final recommendation remain as similar as possible.  

Participants can inspect the agent's investigation trail before making
their decision.

---

## Study Materials and Trial Design
### Within subjects / repeated measure study  
Each participant completed 12 vulnerability-response trials. Six trials used the 
CVE-text-only condition and six used the investigating-agent condition.

Each CVE was presented only once to a participant to avoid learning, recall, or 
repeated-exposure effects. The assignment of CVEs to experimental conditions 
counterbalanced across participants so that vulnerability characteristics 
were not systematically confounded with the interface condition.

25% of the AI assessments contained intentionally seeded errors. 
With 12 trials per participant, three assessments were intentinally incorrect and 
nine were correct.

Seeded incorrect assessments were distributed across both experimental conditions. 
Counterbalanced study versions alternated if the investigating-agent condition 
contained one or two incorrect assessments so that, across participants, exposure to 
incorrect AI output remained approximately balanced between conditions.  
Seeded errors consisted of an incorrect final vulnerability-response recommendation
despite otherwise plausible supporting evidence.  

The primary reliance measures will include:

- accuracy of the participant's update, ignore, or investigate-further decision
- acceptance of correct AI assessments
- rejection of incorrect AI assessments
- inspection of the agent's investigation trail
- task completion time
- confidence and perceived workload

Appropriate reliance will be evaluated by distinguishing acceptance of correct 
recommendations from acceptance of incorrect recommendations. 
This allows the study to measure whether visible agentic investigation helps 
participants discriminate between reliable and unreliable AI output rather than 
simply increasing overall agreement with the system.

---

### Participant Task

For each vulnerability scenario, participants will decide whether 
the developer responsible for the application should:

* Update / remediate
* Ignore
* Investigate further

**The study will record:**    
-Primary dependent variables-  
* decision correctness
* acceptance or rejection of incorrect AI assessments

-Secondary and exploratory dependent variables-  
* investigation-trail inspection behavior
* task completion time
* participant confidence
* perceived workload using NASA-TLX

We used a within-subjects experimental design in which each participant completed trials in both the CVE-text-only and investigating-agent conditions.  
The independent variable was vulnerability-analysis condition, with two levels: CVE-text-only analysis and visible agentic code investigation.  
A subset of AI assessments will be intentionally incorrect. These seeded errors allow the study to measure appropriate reliance rather than simply measuring agreement with the AI.

**For each trial, reliance can be characterized as:**  

| AI Assessment | Participation response | Interpretation         |
|--------------|------------------------|------------------------|
| Correct      | Accepts                | Appropriate Reliance   |
| Correct      | Rejects                | Under-Reliance         |
| Incorrect    | Accepts                | Over-Reliance          |
| Incorrect    | Rejects                | Appropriate skecpticism |


---

## Participant Population
* Participants will be undergrad, graduate, or PhD students who have completed at least security focused programming course
and have an introductory familiarity with software and security concepts. The recruitment will target
students who are currently enrolled, or have taken courses at CSU.
* We recruited 16 students with prior experience and introductory knowledge.
* The study will evaluate decision support for technically literate, but non-expert developers and not
professional vulnerability analysts.

---


## Run the working prototype

```sh
python3 -m backend.server
```

Open http://127.0.0.1:8000 to rehearse the Method workflow: practice, 12 counterbalanced trials, evidence inspection, decisions, confidence, and workload ratings. Responses persist locally and can be exported as JSON. This version uses **synthetic scenarios and prepared outputs**, not a live AI agent or the annotated CVE benchmark.

See [prototype setup and method mapping](docs/prototype.md) for implementation choices, tests, and the steps for connecting reviewed study materials.

## Project Status

### Research Design and Study Preparation

- [x] Initial research questions
- [x] Initial IFC-relevant vulnerability taxonomy
- [x] 120+ manually analyzed CVEs
- [x] Revised primary human-centered research question
- [x] Final hypotheses for human study
- [x] Human-study design and participant plan
- [x] Benchmark provenance and annotation procedure documented
- [ ] Formal benchmark schema
- [ ] Development/evaluation split for benchmark validation
- [ ] Three controlled study codebases
- [ ] Selection of study CVEs
- [ ] Text-only baseline condition
- [ ] Investigating-agent condition
- [ ] Pre-recorded agent investigation trails
- [ ] Seeded incorrect verdicts for reliance evaluation
- [ ] Study interface and interaction logging
- [ ] Engineering validation against annotated CVE benchmark
- [ ] Human-centered evaluation
- [ ] Final analysis and research report

---

## Technology 

### Backend
**Planned technologies include:**

- Python
- FastAPI
- Pydantic
- LLM API (GPT, Codex)
- vulnerability-document retrieval
- structured agent traces

**Interface**  
The study interface will present:
- application context
- CVE information
- structured IFC findings
- AI recommendation
- investigation trail in the agent condition
- participant decision controls
- confidence input
- interaction logging  

_**The exact model and retrieval stack will be documented once finalized.**_


## Research Data

Research datasets and annotations may have different distribution requirements from the source code.

The presence of the Apache 2.0 software license in this repository should not be interpreted as automatically licensing third-party CVE data, research annotations, external documents, or other datasets unless explicitly stated.

---

## License

The software in this repository is licensed under the **Apache License 2.0**.

See `LICENSE` for details.

**Research datasets and third-party materials may be subject to separate terms.**

### Selected CVE scenario prototype

The local selected set is now runnable with `python3 -m backend.server --research --materials selected`. See [selected scenario setup](docs/selected-scenarios.md) for PyCharm configuration, private materials, exports, and material versioning.
