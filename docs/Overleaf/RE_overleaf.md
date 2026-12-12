# Introduction and Motivation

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
  resources.

These behaviors can be described within information-flow characteristics
such as the source of information, the destination or sink, the
mechanism through which information moves, and the security property
affected. IFC itself does not make a complete vulnerability model, this
project investigates if the information-flow characteristics can provide
a useful way to characterize and analyze vulnerabilities described in
CVE records.

A major challenge is this information is usually distributed across hard
to read descriptions and technical documentation. Manually identifying
relevant sources, sinks, security properties, and flow mechanisms across
large sets of CVE's can take quite some time, and be very difficult to
keep consistent. Large language models (LLMs) may help automate this,
but a single model response can produce incomplete, unsupported, or
incorrect claims. This means we need to investigate if an LLM can
characterize vulnerability information, but also decide if an agentic
process can improve the reliability of that analysis by retrieving
supporting evidence and verifying the generated claims.

The project will investigate a natural progression from a baseline
LLM-based vulnerability characterization to an agentic
evidence-retrieval and verification workflow. The results will be
presented through a human-centered interface that allows users to
explore vulnerabilities, examine evidence and information-flow
relationships, as well as make contextual decisions about which
vulnerabilities require further investigation. This combination of an
automated characterization, evidence-based verification, and interactive
analysis will be intended to reduce repetitive analysis work while
keeping human analysts involved in the interpretation and the security
decision-making.

# Related Work

Information-flow control (IFC) helps to present a framework for
reasoning about how information moves between security domains. The
earlier work by Denning and Denning established formal methods for
certifying that program outputs do not improperly depend on confidential
inputs  [@Denning_Denning_1977]. Sabelfeld and Myers talk about
\"language-based information-flow security and established IFC as a
distinct approach to controlling information propagation within
programs.\"  [@1159651] The paper from Russo and Sabelfeld helps to
compare static and dynamic flow-sensitive security analysis, helping to
highlight the tradeoffs between precision, permissiveness, and runtime
enforcement  [@10.1109/CSF.2010.20]. Scull Pupo and their paper
published with IEEE used a method involving machine learning to assist
dynamic IFC by identifying relevant information sources and sinks
 [@8667979].

Recent research has been using IFC beyond traditional software systems
into machine learning and agentic AI. Tiwari talks about how \"IFC
principles can be incorporated into machine-learning and model
architectures to restrict how information from different security
domains influences model outputs\"  [@299770]. Costa goes further into
applied IFC to autonomous AI agents, talking about how information-flow
policies can be used to control confidentiality and integrity during
agent execution  [@costa2025securingaiagentsinformationflow]. I think
that together, these help to show how IFC can be adapted to be used with
complex AI systems, while also showing the potential for automated
techniques to assist with information-flow analysis.

More related work inside this area of research goes on to investigate
the use of using LLMs for vulnerability and detection while classifying
them correctly. Researcher Zhou evaluates GPT-3.5 and GPT-4 for
detection of vulnerabilities and how LLMs can directly compete with
existing manual approaches. They also talk about how these findings are
important to find limitations and new opportunities for vulnerability
research.  [@10727143]. Another set of research done by Zhou and others
went to examine 58 studies applying LLMs to vulnerability detection and
repair. They show that correct prompting, model adaption, and additional
security knowledge have become extremely valuable when trying to solve
these problems in detection and analysis.  [@10.1145/3708522].

Retrieval augmented generation has recently been emerging as a valid
method for directly improving vulnerability reasoning. Nordqvist used a
RAG system to perform zero-shot vulnerability classification into CWE
categories. This workflow demonstrated that external vulnerability
knowledge can help support classification without specific model
training [@rag]. These few approaches are relevant to this project
because they help provide structured evidence that retrieval can
actually augment a baseline LLM analysis. They do focus primarily on CWE
classification and source-code vulnerability detection instead of an
IFC-oriented analysis of the CVE descriptions.

Most human centered cybersecurity research shows the importance of
supporting the analyst's reasoning instead of relying entirely on
automation. Milani created a prototype that is designed to help
cybersecurity analysts work through their reasoning and talk through
their developing conclusions during their
investigations [@10.1145/3786160.3788472]. The work emphasizes that
effective security tools should support the full thought processes
analysts use to decide evidence and hypothesis. This is relevant to my
proposed system because IFC classifications produced by an automated
agent still should require human interpretation, correction, and
exploration rather than being treated as unquestionable model outputs.

## Research Gap

Existing research uses Information Flow Control (IFC) to enforce or
track flows within active systems, it rarely applies a true IFC focused
lens to analyze actual vulnerability descriptions. Current work does not
directly determine if a CVE contains IFC-relevant characteristics, such
as specific sources, sinks, or implications for confidentiality and
integrity.

This is a critical gap because IFC is a security mechanism, not a
classification model. A CVE may describe an attacker-controlled input
reaching a sensitive resource without explicitly labeling it as an
information flow. Consequently, an automated system must interpret and
map these descriptions to IFC concepts rather than simply enforcing a
predefined policy. This changes the research focus from controlling
flows during execution to using IFC as an analytical framework for
understanding related vulnerabilities.

My proposed project helps to address this by creating an agentic
approach to analyzing and validating IFC characteristics in CVE
descriptions. Instead of relying on a single model prediction, the
system will use automated classification supported by evidence and
verification. Using our coded and verified set of CVE's as a baseline, I
will also explore human-in-the-loop interactions to help reduce manual
labeling efforts. This work intersects IFC, automated vulnerability
analysis, agentic AI, and human-centered security, extending IFC from a
tool for system control to a method for reasoning about vulnerability
data and it's flow within systems.

# Approach

The project will develop and evaluate an agent-assisted pipeline for the
evidence-based characterization of vulnerabilities. The workflow
progresses from baseline LLM characterization to an agentic retrieval
and verification loop, culminating in a human-centered interface for
data exploration.

An existing dataset of 120 manually annotated CVEs will serve as the
benchmark for evaluating the baseline LLM's ability to accurately
characterize information-flow properties.

The second stage extends this baseline into an agentic workflow. A
classification agent will generate an initial characterization, and a
retrieval component will gather supporting evidence from CVE/NVD
records, vendor advisories, CWE descriptions, project documentation,
GitHub issues, and commits. Finally, a verification agent will evaluate
whether the retrieved evidence supports or contradicts each claim. If
evidence is insufficient, the system will perform additional targeted
retrieval before producing a final record containing the classification,
provenance, and confidence score.

The final stage will implement a human-centered interface. Rather than
requiring manual labeling, the interface will allow users to query the
dataset in natural language (e.g., \"Which vulnerabilities involve
external input reaching privileged operations?\") and visualize
source-to-sink relationships. This creates a system where the agent
handles repetitive evidence gathering and verification, while the human
analyst performs high-level interpretation and security decision-making.

# System Vision and Technology {#sec:system-vision}

The design and architecture of the system combines both an agentic
workflow with an iterative reasoning loop using human language, as
illustrated in Figure [1](#fig:agentic-loop){reference-type="ref"
reference="fig:agentic-loop"}.

# Evaluation Plan

The classification benchmark uses the finalized Project corrected labels as
ground truth, derived from the main PI Cases worksheet and the documented code
corrections. The separate Random 20 PI calibration exercise is excluded. The
shared workbook supplies the column names and category definitions. Original
Reese and PI ratings remain available with their provenance.

Cohen's kappa compares Reese's ratings with the finalized reference on 120
unique paired CVEs, separately for language, domain, security_violation,
flow_type, information_source, information_sink, vulnerability_class, and
ifc_relevant. Unknown and Unclear are categories; incomplete pairs and
conflicting duplicate Reese ratings are excluded per field. There is no pooled
kappa. This measures agreement with the finalized reference rather than
independent inter-annotator reliability.

The twelve methodology cases and participant scenarios use those same
finalized classifications for the structured findings in both conditions.
Their deployment contexts and investigation trails are authored prototype
materials. Classification ground truth does not itself determine whether to
update, ignore, or investigate: those response answers come from each
deployment scenario's rubric. The between-subjects study targets 24 participants:
12 in T1 (CVE-text-only analysis) and 12 in T2 (prepared investigation trail).
Each condition has four versions, with three participants per version. Each
participant completes one condition and one version: one fictional practice
case followed by six scored trials containing three seeded recommendation
errors. Both conditions share the same twelve-CVE pool and version assignments.
The four versions balance cases and recommendation correctness; they are not
additional study conditions. The local researcher
table in data/private/finalized-methodology.md records the twelve CVEs, all
eight finalized classifications, and scenario response answers.

The evaluation will contain technical and human-centered components
using the research questions that are located at the end of the
document.

- **For RQ1**, the baseline LLM will be evaluated against the manually
  annotated CVE benchmark. The analysis will measure agreement with
  human annotations for IFC relevance, security property, information
  source, information sink, flow mechanism, vulnerability class, and
  affected component or security boundary. Quantitative measures will
  include precision, recall, F1-score, and overall classification
  accuracy.

- **For RQ2**, three analysis configurations will be compared:

  - \(1\) direct LLM classification

  - \(2\) classification with supplementary evidence retrieval

  - \(3\) classification with supplementary retrieval and the LLM-based
    verification

  these 3 tasks will be evaluated using classification accuracy,
  evidence-supported claim rate, unsupported or contradicted claims, and
  confidence calibration. This comparison will determine whether
  evidence retrieval and verification improve the reliability of
  vulnerability analysis beyond direct LLM classification.

- **For RQ3**, a human-centered study will compare
  vulnerability-analysis tasks performed using standard CVE information
  with tasks performed using the proposed agent-assisted interface.
  Tasks will include identifying vulnerabilities relevant to a
  hypothetical application, determining confidentiality or integrity
  implications, identifying potential information sources and sinks, and
  prioritizing vulnerabilities for further investigation. Dependent
  variables will include task accuracy, completion time, confidence,
  workload, and perceived usefulness. The study will evaluate whether
  the agent-assisted interface improves users ability to identify,
  interpret, and prioritize the information-flow-related vulnerability
  information.

# Deliverables

**Check-ins 1--3:** Finalized vulnerability characterization taxonomy;
validated 120-CVE benchmark; structured vulnerability schema; and
baseline LLM characterization pipeline with preliminary evaluation.

**Check-ins 4--6:** Completed evidence-retrieval and verification
workflow; provenance and confidence tracking; and a comparative analysis
of the three classification configurations (Direct vs. Retrieval vs.
Verified).

**Check-ins 7--8:** Integrated agent-assisted interface with
natural-language exploration and source-to-sink visualizations;
human-centered evaluation results; final system architecture; and a
comprehensive research report.

# Conclusion

This project proposes a human-centered approach to vulnerability
analysis where testing if the use of agentic AI performs scalable
vulnerability characterization, supportive evidence retrieval, and
verifies accurately. This means that a user can focus on interpretation
and system-specific security decisions. By aligning CVE analysis with
IFC (Information Flow Control) relevant characteristics and
evidence-backed human exploration, the project will investigate both the
reliability of automated security analysis and the effectiveness of
human-agent collaboration. The resulting system will provide a strong
foundation for evaluating if agentic AI can reduce repetitive
vulnerability-analysis work without removing humans from critical
security reasoning aspect.

# Use of AI {#use-of-ai .unnumbered}

AI was used to help me with spelling, grammar, and making my abstract
more concise, as well as formatting for the LaTeX file, as I am new to
writing in LaTeX.

![Agentic loop and workflow for the system
design.](./FLOWCHART FOR SYSTEM DESIGN.pdf){#fig:agentic-loop
width="100%"}

**Research Questions**

1.  **RQ1**, How accurately can an agentic system identify if, and how
    vulnerabilities can be addressed by Information Flow Control from
    CVE descriptions?

2.  **RQ2**, Can the agentic process of fetching supplementary
    documentation and LLM's that are used to judge truly improve the
    reliability of LLM based vulnerability analysis?

3.  **RQ3**, How does interaction with an agentic vulnerability-analysis
    system affect a human analyst's ability to understand the impact and
    how to address potential vulnerabilities within their systems?
