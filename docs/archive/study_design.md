# Study Design

## Research Question

### **RQ:**  
How does an AI agent that investigates a vulnerability within a
developer's code affect vulnerability-response decisions and appropriate
reliance compared with an AI system that reasons only from the CVE
description?

## Hypotheses

### **H1:**  
Participants will make more correct update, ignore, or
investigate decisions in the investigating-agent condition.

### **H2:**  
Participants who inspect the investigation trail will reject
incorrect AI verdicts more often.

## Participants

Target:
16 students enrolled in or having completed upper-level
computer/network security coursework.

## Study Design

Within-subjects.

Condition A:
CVE-text-only AI analysis.

Condition B:
Investigating AI agent with visible investigation trail.

Counterbalanced presentation order.

## Materials

- 3 small controlled codebases
- 12 selected CVEs
- pre-recorded AI outputs
- pre-recorded agent investigation trails
- intentionally incorrect verdicts in 25% of trials

## Participant Task

For each vulnerability:

1. Inspect the application context.
2. Review the AI output.
3. Choose:
   - Update
   - Ignore
   - Investigate further
4. Report confidence.
5. Optionally inspect the investigation trail.

## Independent Variable

AI assistance type:
- CVE-text reasoning
- agentic code investigation

## Dependent Variables

- decision correctness
- incorrect-verdict acceptance
- investigation-trail inspection
- completion time
- confidence
- NASA-TLX workload

## Counterbalancing

...

## Ground Truth

...

## Analysis Plan

...