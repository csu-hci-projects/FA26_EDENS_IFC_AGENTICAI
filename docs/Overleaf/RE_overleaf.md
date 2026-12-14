::: CCSXML
\<ccs2012\> \<concept\> \<concept_id\>10003120\</concept_id\>
\<concept_desc\>Human-centered computing\</concept_desc\>
\<concept_significance\>500\</concept_significance\> \</concept\>
\<concept\> \<concept_id\>10002978.10002991\</concept_id\>
\<concept_desc\>Security and privacy Security services\</concept_desc\>
\<concept_significance\>500\</concept_significance\> \</concept\>
\<concept\> \<concept_id\>10002978.10002986\</concept_id\>
\<concept_desc\>Security and privacy Formal methods and theory of
security\</concept_desc\>
\<concept_significance\>500\</concept_significance\> \</concept\>
\</ccs2012\>
:::

# Introduction

Severity metrics like the Common Vulnerability Scoring System (CVSS)
provide an important way to assess the potential impact and severity of
software vulnerabilities. However, severity scores alone do not describe
how attacker-controlled or sensitive information moves through a
vulnerable system. Two vulnerabilities may have similar severity scores
while involving extremely different information-flow behaviors, security
properties, and system boundaries.

For example, vulnerabilities may involve:

- Attacker-controlled network input reaching a database or other
  protected resource

- Untrusted input reaching privileged command execution

- Stored content reaching a browser or Document Object Model (DOM)

- Sensitive information being exposed through a network response

- Unauthorized access to files, application state, or other protected
  resources

These behaviors can be described within information-flow characteristics
such as the source of information, the destination or sink, the
mechanism through which information moves, and the security property
affected. IFC itself does not make a complete vulnerability model; this
project investigates if the information-flow characteristics can provide
a useful way to characterize and analyze vulnerabilities described in
CVE records.

A major challenge is this information is usually distributed across
hard-to-read descriptions and technical documentation. Manually
identifying relevant sources, sinks, security properties, and flow
mechanisms across large sets of CVEs can take quite some time, and be
very difficult to keep consistent. Large language models (LLMs) may help
automate this, but a single model response can produce incomplete,
unsupported, or incorrect claims.

This project focuses on the human decision that follows a vulnerability
assessment: whether to update or remediate, ignore, or investigate
further. The central question is whether access to investigation
evidence helps users make accurate decisions and distinguish correct
from incorrect automated recommendations. The current prototype presents
a consistent IFC-oriented finding format and prepared recommendations in
two interfaces, one of which additionally exposes an agent documentation
and recommendation trail.

The present evaluation uses real CVEs and finalized classifications
together with authored deployment contexts and prepared investigation
records. It does not execute a live agent against participant code. Live
retrieval, verification, and code investigation remain broader system
directions; the current human study examines decision support from the
available evidence and interface. A separate 120-CVE benchmark supports
evaluation of the structured representation and supporting pipeline.

## Research Question and Hypotheses

The primary research question was how access to a prepared investigation
trail related to vulnerability-response decisions and reliance on
recommendations when both interfaces displayed the same case context,
finding, and advice.

- **RQ1a:** How did trail access relate to decision accuracy?

- **RQ1b:** How did trail access relate to rejection of incorrect
  recommendations and acceptance of correct recommendations?

- **RQ1c:** How did pre-decision trail opening relate to rejection of
  incorrect recommendations within T2, and how did confidence, decision
  time, and workload compare across conditions?

<!-- -->

- **H1 --- Decision accuracy:** The trail condition would have higher
  decision accuracy than the text condition.

- **H2 --- Incorrect-advice rejection:** The trail condition would
  reject a greater proportion of incorrect recommendations than the text
  condition.

- **H3 --- Trail inspection:** Within T2, incorrect recommendations
  would be rejected more often on trials in which participants opened a
  trail before deciding.

# Related Work

#### Information flow.

Denning and Denning formalized secure flow certification. Sabelfeld and
Myers surveyed language-based controls on which data can influence
program outputs [@denning1977; @sabelfeld2003]. Russo and Sabelfeld
characterized trade-offs between dynamic and static flow-sensitive
analysis [@russo2010]. GUARDIAML used machine learning to identify
candidate sources and sinks for dynamic IFC, while Tiwari et al. imposed
information-flow restrictions on which training data could influence an
output through a modular model architecture [@pupo2019; @tiwari2024].
The present study used source, sink, and flow type as descriptive
attributes of vulnerability records. Program execution and policy
enforcement were outside that use of IFC.

#### Vulnerability analysis and retrieval.

Zhou et al. evaluated language models for code-level vulnerability
detection, and their later review examined how prompting, model
adaptation, and security knowledge were used for detection and
repair [@zhou2024; @zhou2025]. Lewis et al. combined retrieved documents
with model generation for knowledge-intensive tasks. Nordqvist et
al. applied retrieval to zero-shot mapping of vulnerability descriptions
to Common Weakness Enumeration categories [@lewis2020; @nordqvist2026].
ReAct illustrated how a model could interleave planning and external
actions to gather information [@yao2023]. These studies motivated the
longer-term design of a tool that gathers and documents evidence. The
class study used prepared documentation to examine a later decision in
the workflow: whether a developer should act on the recommendation in a
specific deployment.

#### Analyst reasoning and reliance.

Milani et al. developed the Threat Hunter Board to help analysts
document reasoning and organize investigative leads [@milani2026].
Amershi et al. identified human--AI interaction guidelines that include
supporting user correction and explaining system
behavior [@amershi2019]. Lee and See described how trust shapes reliance
on automation, and Schemmer et al. distinguished reliance on correct
advice from reliance on one's own correct
judgment [@lee2004; @schemmer2023]. Bansal et al. found that
explanations could increase advice acceptance regardless of correctness,
and Buçinca et al. found that interventions requiring active
deliberation could reduce overreliance [@bansal2021; @bucinca2021].
Guided by these findings, the evaluation tracked both accepting correct
advice and rejecting incorrect advice. Because the interface did not
elicit a decision before presenting the recommendation, these measures
describe final choices and cannot distinguish agreement from a change of
mind.

## Research Gap

Prior work on IFC provides concepts for describing information
propagation, while prior work on vulnerability detection and retrieval
focuses on identifying or classifying vulnerabilities. A separate
decision remains after a vulnerability has been characterized: whether
the evidence warrants a particular response in a specific deployment.
This project studied that decision by combining IFC-oriented findings
and authored deployment scenarios with an agent assisted documentation
trail. Measuring decision accuracy alongside correct-advice acceptance
and incorrect-advice rejection let the evaluation distinguish whether a
response matched the scenario key and whether it followed the displayed
advice.

# System and Study Materials {#sec:aligned-system}

The application prototype supported vulnerability-response decisions
using real CVEs, finalized IFC-oriented classifications, and authored
deployment scenarios. It holds the finding format, response options, and
recommendation terminology consistent across two interfaces. The
manipulated interface feature is access to a prepared agent
investigation into available sources and, where available, expandable
plain-language evidence summaries. The evaluation concerns the
presentation of investigation evidence rather than the accuracy or
performance of live agent execution.

## Structured Vulnerability Representation

The representation followed the shared annotation code book. It included
security violation, flow type, information source, information sink,
vulnerability class, implementation language, application domain, IFC
relevance, and supporting notes or evidence. The current `flow_type`
field combined explicit-flow and implicit-flow categories, including
timing, termination, resource, and response-discrepancy mechanisms. The
participant-facing finding presented the relevant security property,
source, sink, flow mechanism, and vulnerability class.

CVE classification ground truth and deployment-response ground truth
served different purposes. Finalized classifications described
vulnerability characteristics. Each authored deployment scenario had a
separate reference response specifying whether the developer should
update/remediate, ignore, or investigate further. The deployment context
determined the reference action.

## T1: CVE-Text-Only Interface

T1 presented application context, a CVE description, a structured
IFC-oriented finding, and a prepared recommendation. Participants
receive no agent findings trail or trail-specific evidence summaries.
"Text-only" denotes the absence of the additional trail. The interface
still includes application context and the structured finding. The
displayed recommendation is selected from prepared materials rather than
generated by a model during the session.

## T2: Prepared Agent Findings Trail

T2 presents the same types of case information and additionally provided
an expandable agent source findings trail. Authored steps may describe
dependency and version checks, relevant calls, source-to-sink
relationships, execution-path applicability, or patch evidence. Steps
included supporting evidence and references that may offer expandable
plain-language summaries. Participants decided whether to inspect this
material. These records represented stipulated investigation evidence
within the authored scenario, not observations produced by a live agent
during the trial.

## Benchmark and Reference Annotations

The project uses an existing benchmark of 120 manually annotated CVEs
selected from approximately 45,000 NVD-derived records collected from
January 2025 onward. Candidate selection used broad rule-based filtering
for potential IFC relevance, clustering, audit sampling, and manual
review of candidate and potentially missed cases. Two annotators, a PhD
researcher and myself, the primary student researcher, independently
annotated cases using shared rules and a codebook.

The finalized *Project corrected* classifications now serve as the
reference. The researcher view compares the student researcher's ratings
with this reference using eight separate nominal Cohen's kappa scores on
the 120 paired main Cases CVEs. This measures agreement with a finalized
reference and must not be interpreted as independent inter-annotator
reliability. The original student to PI comparison is retained
separately. The same finalized classifications are used for each
selected CVE in both interfaces.

The benchmark supports a separate engineering evaluation of the
structured representation and supporting analysis pipeline.
Attribute-level agreement, precision, recall, and F1 may be reported
where supported by an actual evaluation. No single aggregate kappa value
or unreported pipeline result is asserted here. Benchmark agreement does
not establish interface effectiveness, deployment-response correctness,
or live-agent accuracy.

## Implementation and Reproducibility

The browser interface and Python backend served prepared scenario
records and logged decisions, interaction events, timing, and
questionnaire responses. Each session saved its condition, version,
shuffled trial order, and case materials. The design hash identified the
release used in the analysis. The scenario records defined the original
CVE, finalized IFC finding, deployment context, reference action, and
prepared recommendations. This separation allowed recommendation
correctness to vary while the case materials stayed fixed.

The study protocol, including allocation and timing, was recorded in
`docs/six-case-study.md`. The launcher was `run.py`, and the session
logic was in `backend/study.py`. The analysis used protected session
exports from the recorded study and verified the six scored trials and
three seeded errors per retained session.

## System Vision and Technology {#sec:system-vision}

The prototype implemented the decision-support interface of a proposed
vulnerability-analysis workflow. A future investigator could gather and
verify evidence and produce a documentation trail in the same format as
the study materials. The present evaluation tested how participants
responded to prepared trails.

# Methodology {#sec:aligned-methodology}

The current study is an exploratory, between-subjects comparison of two
vulnerability-response interfaces. It examines decision accuracy and
appropriate reliance when participants receive CVE based findings with
or without a visible agent assisted documentation trail. Each
participant selects one condition and completes six cases in that
condition.

The prototype uses real CVEs and finalized IFC classifications, together
with authored deployment scenarios, recommendations, and agent assisted
documentation trails. The trails are prepared study materials; the
prototype does not run a live agent against a participant's codebase.
The current evaluation therefore examines decision support from visible
investigation evidence, rather than live agent performance.

## Participants

The exploratory between-subjects class study targeted 24 completions,
with 12 per condition and three per condition--version combination. The
revised CS 567 class recruitment criteria called for CSU students aged
18 or older who had completed or were taking a security-focused
programming course. The app collected self-reported programming
experience and security coursework. The study used the CS 567 class
consent form. Participants reviewed the study purpose, procedures, and
voluntary nature of participation before beginning. The online form
collected an affirmative consent choice, typed signature, name, and date
and then provided a generic setup link. The study setup also recorded a
voluntary-participation acknowledgment and assigned a participant code.
Signed forms were stored separately from study responses, with no
database link between the two. Earlier versions of the consent form were
retained for participants who had already consented.

## Study Conditions

Both conditions presented an application context, a CVE description, a
structured IFC-oriented finding, and a prepared vulnerability-response
recommendation. The finding used the same representation in both
interfaces, including security property, information source, sink, flow
mechanism, and vulnerability class.

- **T1 --- CVE-text-only analysis:** Participants reviewed the case
  information, structured finding, and recommendation without an agent
  assisted documentation trail.

- **T2 --- Prepared agent assisted documentation trail:** Participants
  received the same case information and could expand an authored trail
  containing investigation steps, supporting evidence, and references.
  Where available, steps also offered expandable plain-language evidence
  summaries.

Both conditions used the same pool of 12 CVEs. A fixed shuffle with seed
`56720261018` mapped the ordered case identifiers to positions A--L
(Table [\[tab:aligned-cases\]](#tab:aligned-cases){reference-type="ref"
reference="tab:aligned-cases"}).
Table [2](#tab:aligned-versions){reference-type="ref"
reference="tab:aligned-versions"} shows how the four versions assigned
cases and recommendation correctness. Each participant completed one
version in one condition. Each version included six cases, with three
correct and three intentionally incorrect recommendations. Each CVE
appeared once with correct advice and once with incorrect advice across
the versions of each condition. Seeded errors changed the final
recommendation while keeping the scenario, structured finding, and
evidence fixed.

The deployment used a one-time catch-up rule that assigned new starts to
T2 until its combined active and completed count caught up with T1.
After catch-up, the server selected randomly among conditions with open
slots. Within a condition the server selected among the least-filled
versions, breaking ties randomly. It shuffled trial order separately for
each participant and saved the resulting trial plan and case materials
with the session. Active and completed sessions occupied slots;
withdrawals and inactive sessions released slots. Catch-up and the final
condition imbalance informed the interpretation of the analysis.

::: {#tab:aligned-versions}
  Version   Cases presented   Correct recommendation   Incorrect recommendation
  --------- ----------------- ------------------------ --------------------------
  V1        A--F              A, B, C                  D, E, F
  V2        G--L              G, H, I                  J, K, L
  V3        A--F              D, E, F                  A, B, C
  V4        G--L              J, K, L                  G, H, I

  : Fixed case and recommendation assignments shared by T1 and T2.
:::

[]{#tab:aligned-cases label="tab:aligned-cases"} This mapping follows
the current selected-material order and release seed. It is identical in
T1 and T2. Changes to the source material order require rechecking this
table against the frozen design.

  Position   CVE              Versions
  ---------- ---------------- ----------
  A          CVE-2025-10303   V1, V3
  B          CVE-2025-67637   V1, V3
  C          CVE-2025-27018   V1, V3
  D          CVE-2025-24457   V1, V3
  E          CVE-2025-12955   V1, V3
  F          CVE-2025-54078   V1, V3
  G          CVE-2025-55295   V2, V4
  H          CVE-2025-58159   V2, V4
  I          CVE-2025-2109    V2, V4
  J          CVE-2024-1211    V2, V4
  K          CVE-2025-49575   V2, V4
  L          CVE-2024-10628   V2, V4

  : Selected CVE identifiers corresponding to the version table.

::: {#tab:aligned-versions}
  Version   Cases   Correct recommendation   Incorrect recommendation
  --------- ------- ------------------------ --------------------------
  V1        A--F    A, B, C                  D, E, F
  V2        G--L    G, H, I                  J, K, L
  V3        A--F    D, E, F                  A, B, C
  V4        G--L    J, K, L                  G, H, I

  : Fixed case and recommendation assignments shared by both conditions.
  Correctness is relative to the scenario-specific response reference.
:::

## Procedure

1.  Participants reviewed the consent information and study
    instructions. The interface collects a voluntary-participation
    acknowledgment, participant code, background information, and
    condition selection.

2.  Participants completed one standardized fictional practice case in
    their assigned interface. Practice responses and practice time are
    excluded from study outcomes.

3.  Participants completed six cases. Each presents application context,
    CVE information, the structured finding, and a prepared
    recommendation. T2 participants may additionally inspect the trail
    and available evidence summaries. For each case, participants choose
    *update/remediate*, *ignore*, or *investigate further*.

4.  After submission, the interface showed the original case and the
    locked decision. Participants reported confidence on a 1--5 scale,
    their main reason, the information used (multiple selection), and
    recommendation influence on a 1--5 scale. T2 trails remained
    available during review. No correctness feedback is provided between
    cases.

5.  After all six cases and their questionnaires, participants completed
    one adapted NASA-TLX workload questionnaire and may provide final
    feedback. The completion debrief explained the three seeded
    incorrect recommendations and the use of prepared study materials.

<figure id="fig:aligned-procedure" data-latex-placement="htbp">

<figcaption>Current participant procedure. Each participant completes
one condition and six scored cases. The separate 120-CVE benchmark is
not part of this participant sequence.</figcaption>
</figure>

## Measures and Scoring {#sec:aligned-measures}

For scored case $i$ from participant $p$, let $d_{pi}$ be the
participant's selected action, $g_i$ the scenario-specific reference
action, and $r_{pi}$ the displayed recommendation. Define decision
correctness $C_{pi}=\mathbf{1}(d_{pi}=g_i)$, recommendation acceptance
$A_{pi}=\mathbf{1}(d_{pi}=r_{pi})$, and recommendation correctness
$Q_{pi}=\mathbf{1}(r_{pi}=g_i)$, where $\mathbf{1}$ is the indicator
function. These comparisons concern deployment-response answers, not the
CVE classification labels.

The primary measures for a completed participant are: $$\begin{align*}
\mathrm{Accuracy}_p &= \frac{1}{6}\sum_{i=1}^{6} C_{pi},\\
\mathrm{CorrectAcceptance}_p &= \frac{\sum_{i=1}^{6}Q_{pi}A_{pi}}{\sum_{i=1}^{6}Q_{pi}},\\
\mathrm{IncorrectRejection}_p &= \frac{\sum_{i=1}^{6}(1-Q_{pi})(1-A_{pi})}{\sum_{i=1}^{6}(1-Q_{pi})}.
\end{align*}$$ The last two denominators are each three for a completed
session. Acceptance means choosing the recommended action. Rejection
means selecting another action. Because there are three response
options, rejecting an incorrect recommendation does not necessarily mean
choosing the correct action. Decision accuracy and rejection are
therefore reported separately.

::: {#tab:aligned-reliance}
  Recommendation   Response   Interpretation
  ---------------- ---------- ------------------------
  Correct          Accept     Appropriate reliance
  Correct          Reject     Under-reliance
  Incorrect        Accept     Over-reliance
  Incorrect        Reject     Appropriate skepticism

  : Reliance categories. Appropriate skepticism does not by itself
  establish a correct response.
:::

#### Inspection and self-report.

Secondary and exploratory measures included trail opening and closing,
evidence summary interactions, case completion time, confidence,
decision reasons, self-reported information use, recommendation
influence, and perceived workload. Trail interactions during post-case
review are logged separately from inspection before the decision;
opening a trail is an interaction measure, not proof that its contents
were read or understood.

#### Completion time.

Case timing begins when a case is displayed and ends when the decision
is submitted. Server timestamps determine saved durations. Time away
from an unfinished case is included; reopening the case does not reset
its timer. Practice and post-case questionnaire time are excluded from
cumulative case time, and questionnaire duration is recorded separately.
Participants see no timers or timing summaries.

#### Perceived workload.

Workload was collected once after the six cases using adapted NASA-TLX
items covering mental demand, physical demand, temporal demand,
performance, effort, and frustration. Ratings range from 0 to 100 in
steps of five and are combined using an unweighted mean (Raw TLX).
[@hart1988]

## Analysis and Interpretation {#sec:aligned-analysis}

The analysis summarized each participant's six case scores, mean
confidence, and median decision time, then compared conditions using
participant-level summaries. Each participant contributed one adapted
Raw TLX score. For trail opening, the analysis counted decisions with a
pre-decision opening separately from post-decision interactions. It
examined whether both opened and unopened incorrect-advice trials were
available for H3.

The analysis script (`scripts/analyze_final_study.py`) deduplicated
exports by session ID and retained completed, non-excluded,
non-synthetic study sessions from one design release. It recomputed
accuracy and acceptance from selected actions, saved recommendations,
and scenario keys and checked them against the logged scores. The
participant was the unit of analysis. Condition means averaged
participant-level scores. For each outcome the two-sided exact
permutation comparison used the absolute difference in group means and
enumerated all 126 allocations of nine participants to groups of five
and four. Reported $p$ values were unadjusted and exploratory. Catch-up
allocation and differences in participant background weakened the
exchangeability assumption. A descriptive sensitivity analysis applied
the self-reported coursework criterion.

# Results

## Participation and Primary Outcomes

Nine participants completed the study (T1: five, T2: four), contributing
54 scored decisions. The T1 version counts for V1--V4 were 1, 1, 2, and
1, and T2 had one participant per version. Five T1 participants and one
T2 participant reported qualifying security coursework.

Table [4](#tab:primary){reference-type="ref" reference="tab:primary"}
reports the three primary outcomes. Mean decision accuracy was 10.0
percentage points higher in T2 (RQ1a).
Figure [2](#fig:accuracy){reference-type="ref" reference="fig:accuracy"}
shows that participant scores overlapped across interfaces, including
one participant in each condition who answered one of six cases
correctly. For RQ1b, T2 had a higher observed rejection rate for
incorrect advice and a lower observed acceptance rate for correct
advice. The comparisons were inconclusive given the sample and
allocation.

::: {#tab:primary}
  Outcome                          T1 ($n=5$)      T2 ($n=4$)   Difference     $p$
  --------------------------- --------------- --------------- ------------ -------
  Decision accuracy             56.7% (17/30)   66.7% (16/24)      $+10.0$    .706
  Rejected incorrect advice      60.0% (9/15)    66.7% (8/12)       $+6.7$   1.000
  Accepted correct advice       73.3% (11/15)    66.7% (8/12)       $-6.7$   1.000

  : Primary outcomes. Percentages are participant means. Fractions give
  trial counts. Differences are T2 minus T1 in percentage points.
:::

<figure id="fig:accuracy" data-latex-placement="htbp">
<div class="picture">
<p>(348,110) (70,26)<span>(1,0)<span>240</span></span>
(70,24)(40,0)<span>7</span><span>(0,1)<span>4</span></span>
(70,15)<span>(0,0)<span>0</span></span>
(110,15)<span>(0,0)<span>1</span></span>
(150,15)<span>(0,0)<span>2</span></span>
(190,15)<span>(0,0)<span>3</span></span>
(230,15)<span>(0,0)<span>4</span></span>
(270,15)<span>(0,0)<span>5</span></span>
(310,15)<span>(0,0)<span>6</span></span> (190,2)<span>(0,0)<span>Correct
decisions out of six</span></span> (60,79)<span>(0,0)[r]<span>T1
Text</span></span> (60,48)<span>(0,0)[r]<span>T2 Trail</span></span>
(70,79)<span>(1,0)<span>240</span></span>
(70,48)<span>(1,0)<span>240</span></span> (110,79) (190,79) (230,74)
(230,84) (270,79) (110,48) (230,48) (270,48) (310,48)</p>
</div>
<figcaption>Participant-level decision accuracy by interface. Each dot
represents one participant. The two T1 participants with four correct
decisions are stacked.</figcaption>
</figure>

Applying the coursework criterion retained six submissions. The five T1
participants averaged 56.7% accuracy and the single remaining T2
participant scored 16.7%. This restricted comparison shows how strongly
the aggregate results depended on group composition and provides little
basis for estimating a condition effect.

## Trail Opening, Confidence, Time, and Workload

T2 participants opened the trail before submitting 22 of 24 decisions,
including all 12 decisions with incorrect recommendations. Without an
unopened incorrect-advice trial, the study could not test H3. The event
measured access to the trail, leaving the extent of reading or
comprehension unknown. Table [5](#tab:secondary){reference-type="ref"
reference="tab:secondary"} gives the secondary outcomes for RQ1c. The
largest observed difference was in time. The average participant median
was about 46 seconds higher in T2, while mean confidence differed by
0.08 points and workload by about five points.

::: {#tab:secondary}
  Outcome                      T1 ($n=5$)   T2 ($n=4$)    $p$
  -------------------------- ------------ ------------ ------
  Confidence (1--5)                  3.50         3.58   .889
  Median case time (s)              49.58        95.42   .198
  Adapted Raw TLX (0--100)          34.67        29.58   .643

  : Secondary outcomes. Each estimate is a mean across participants.
  Time summarizes participant medians in seconds.
:::

## Agreement with the Annotation Reference

Table [6](#tab:benchmark){reference-type="ref"
reference="tab:benchmark"} reports agreement between the student ratings
and the finalized reference for the 120 paired CVEs. Exact agreement
ranged from 112 to 119 cases by field, and kappa ranged from .919 to
.929. The comparison included a finalized reference informed by the
annotation process, so these scores describe agreement with the
reference. Independent inter-annotator reliability and automated
classification accuracy require separate comparisons.

::: {#tab:benchmark}
  Field                   Exact matches   Cohen's $\kappa$
  --------------------- --------------- ------------------
  Language                      116/120               .922
  Domain                        115/120               .923
  Security violation            117/120               .919
  Flow type                     117/120               .923
  Information source            113/120               .925
  Information sink              112/120               .922
  Vulnerability class           112/120               .924
  IFC relevance                 119/120               .929

  : Student annotation agreement with the finalized reference across 120
  CVEs per field.
:::

# Discussion

Participants with access to a trail had higher observed decision
accuracy and rejected more incorrect recommendations. They also accepted
fewer correct recommendations. The opposite directions of the two
reliance measures leave open whether access to a trail helped
participants distinguish good advice from bad advice or simply
encouraged more scrutiny of all advice. The near-universal opening of
trails shows that participants used the control offered by the
interface. Responses to correct and incorrect advice and a measure of
actual evidence use are both needed to understand what happened after a
trail was opened.

## Limitations

Nine completions fell short of the target of 24 and the class minimum of
20 for a between-subjects design. Catch-up allocation, uneven version
counts, and the concentration of participants reporting security
coursework in T1 make group differences hard to attribute to the
interface. The eligibility sensitivity analysis leaves only one T2
participant. Decision time included time away from the task and can only
approximate review effort. T2 combined additional evidence with an
expandable presentation and optional summaries, so the study could not
isolate which of these features mattered. The 12 real CVEs appeared in
authored deployment scenarios, with intentionally wrong advice in half
the cases. This controlled the opportunities to accept or reject advice
but may have changed participants' expectations relative to real triage.
The student sample and prepared materials limit generalization to
professional analysts and live investigator systems.

## Future Work

A follow-up should verify eligibility before assigning participants,
balance versions across interfaces, and recruit enough participants to
estimate group differences with meaningful precision. An initial unaided
decision could distinguish pre-existing agreement from a
recommendation-driven change of mind. Holding evidence content fixed
across two presentations would help measure what the expandable trail
contributes. A separate engineering evaluation could compare CVE-only
classification with evidence-assisted classification on held-out cases,
reporting attribute-level agreement and how often external evidence
supports the resulting claims. A subsequent study could evaluate the
usefulness of traces generated by a live investigator.

# Conclusion

This class study evaluated prepared investigation trails as decision
support for vulnerability response. Across nine participants, the trail
group had higher observed accuracy and higher rejection of incorrect
advice, alongside lower acceptance of correct advice. Frequent trail
opening established that participants accessed the evidence display,
while sample size and allocation limited stronger inferences about
accuracy or reliance. The study provides a shared-case protocol and
outcome definitions for a larger evaluation.

# Use of AI

AI(ChatGPT) was used to assist with spelling, grammar, concision, and
LaTeX formatting. I used Codex's assistance preparing the results
figure.

The research questions, study design, annotation procedure, experimental
conditions, hypotheses, and interpretation of the research were
developed by myself and reviewed by supervising research collaborators.

::: acks
To Dr. McCall, for the support and guidance throughout the process.

To Rashidul, for guidance, and helping with research support.
:::
