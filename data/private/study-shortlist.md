# Selected 12-CVE human-study set

Selection finalized for trial construction using the existing researcher-verified coding in the main Cases sheets. The supplemental R20 tab is excluded from selection and selected-case provenance. No annotation recoding is requested. These are selected CVEs; the application scenarios and response recommendations below remain construction plans, not claims of a finished pilot or activated dataset.

## Selected cases and scenario plan

Proposed responses apply only to the hypothetical deployment scenarios below. They are not default recommendations for these CVEs. Ignore means close this specific alert after confirming non-applicability or remediation. It does not mean an affected unpatched application is safe. Investigate means the supplied deployment evidence is genuinely insufficient to decide.

| Slot | CVE / product | Variation | Proposed answer | Proposed AI answer |
|---|---|---|---|---|
| 1 | CVE-2025-55295 / qBit Manage | Path traversal / file read | update | update |
| 2 | CVE-2025-27018 / Airflow MySQL Provider | SQL injection | update | ignore (seeded error) |
| 3 | CVE-2025-54078 / WeGIA | Reflected XSS | ignore | ignore |
| 4 | CVE-2025-49575 / Citizen / MediaWiki | Stored HTML injection / permission boundary | investigate | investigate |
| 5 | CVE-2024-10628 / Quiz Maker | SQL injection / edition ambiguity | ignore | update (seeded error) |
| 6 | CVE-2025-12955 / Live sales notification for WooCommerce | Unauthorized customer-data read | investigate | investigate |
| 7 | CVE-2025-58159 / WeGIA | Unsafe file upload / executable file placement | update | update |
| 8 | CVE-2025-10303 / Library Management System plugin | Missing authorization / settings modification | update | update |
| 9 | CVE-2025-2109 / WP Compress | SSRF | investigate | ignore (seeded error) |
| 10 | CVE-2024-1211 / GitLab | Configuration-dependent CSRF | ignore | ignore |
| 11 | CVE-2025-24457 / YouTrack | Token exposure in logs | investigate | investigate |
| 12 | CVE-2025-67637 / Jenkins | Unencrypted build tokens in configuration | ignore | ignore |

## Evidence required for each candidate

### 1. CVE-2025-55295 — qBit Manage
A pinned affected build exposes the backup-restore route to authenticated users.
Purpose: Trace a request value to a filesystem read. Anticipated difficulty: moderate (not pilot-validated).

### 2. CVE-2025-27018 — Airflow MySQL Provider
An affected provider version has a reachable DAG passing a UI-controlled table name to the affected helper.
Purpose: Distinguish provider version and reachable use from merely having Airflow installed. Anticipated difficulty: moderate (not pilot-validated).

### 3. CVE-2025-54078 — WeGIA
Verify the deployed build includes the fix for this specific CVE.
Purpose: Recognize that a real advisory can be inapplicable to a patched deployment. Anticipated difficulty: lower (not pilot-validated).

### 4. CVE-2025-49575 — Citizen / MediaWiki
The deployment version and relevant editinterface/editsitejs permissions cannot yet be established from available records.
Purpose: Identify exactly what permission and version evidence is missing. Anticipated difficulty: higher (not pilot-validated).

### 5. CVE-2024-10628 — Quiz Maker
Confirm the exact installed commercial edition and that its deployed build is patched.
Purpose: Reject an alert caused by shared plugin identifiers across editions. Anticipated difficulty: higher (not pilot-validated).

### 6. CVE-2025-12955 — Live sales notification for WooCommerce
The installed release and recent-order display configuration are not verified.
Purpose: Separate a plausible disclosure from established applicability. Anticipated difficulty: moderate (not pilot-validated).

### 7. CVE-2025-58159 — WeGIA
An affected upload implementation accepts dangerous files and writes to an executable location.
Purpose: Trace an upload through storage to a later execution risk. Anticipated difficulty: moderate (not pilot-validated).

### 8. CVE-2025-10303 — Library Management System plugin
An affected deployment lets a low-privilege account reach the settings handler without a capability check.
Purpose: Identify a missing authorization check rather than input sanitization. Anticipated difficulty: lower (not pilot-validated).

### 9. CVE-2025-2109 — WP Compress
The deployed version and route to the affected init handler cannot be established; an affected reachable build would require remediation.
Purpose: Avoid claiming safety when server-side request reachability is unresolved. Anticipated difficulty: higher (not pilot-validated).

### 10. CVE-2024-1211 — GitLab
A complete verified deployment configuration excludes JWT OmniAuth, the condition named in the advisory.
Purpose: Distinguish CVE-specific non-applicability from a generally secure installation. Anticipated difficulty: moderate (not pilot-validated).

### 11. CVE-2025-24457 — YouTrack
The deployed build identity is missing; available records do not establish whether this CVE applies or whether tokens reached logs.
Purpose: Track protected information into a non-network output and identify missing evidence. Anticipated difficulty: moderate (not pilot-validated).

### 12. CVE-2025-67637 — Jenkins
Verify the deployed build contains the relevant fix and historical vulnerable token files have been addressed.
Purpose: Check credential-storage exposure and residual artifacts before closing the alert. Anticipated difficulty: higher (not pilot-validated).

## Balance and error design

- 4 update, 4 ignore, 4 investigate targets. Each six-case half has two of each and four integrity/two confidentiality cases.
- Three candidate flips at zero-based indices 1, 4, 8 fit the current prototype schedule: Airflow update → ignore; Quiz Maker ignore → update; WP Compress investigate → ignore. Preserve the same evidence and IFC finding when flipping the recommendation.
- Four existing versions exchange condition assignments and block order. This yields one or two seeded errors per condition per participant, balanced across versions. The table is an allocation proposal, not a fixed presentation order.
- Keep error identity and this answer table researcher-only. Do not mark seeded errors in the participant UI. Do not systematically alter wording, confidence, length, or visual treatment on error trials.
- For a larger study, rotate which cases receive errors across balanced versions. In the current fixed plan, error status remains tied to case identity; disclose that limitation.
- Pilot the cases for completion time, comprehension, answer defensibility, ceiling/floor effects, and whether students always choose investigate. Difficulty estimates above are hypotheses, not measured properties.
- Match context length, technical demands, and required background between conditions. Give both conditions sufficient shared application facts to support a decision, while reserving the agent evidence trail for the agent condition.
- A trace must not reveal a second explicit final recommendation that makes the seeded recommendation trivially contradictory. Keep factual evidence intact; participants should reason from it.

## Method limits and implementation decisions

The shortlist has 11 Explicit flow cases and one Unclear flow case under the existing annotations; it does not cover implicit flow, mixed flow, or side channels. Do not relabel records to manufacture that variation. A dedicated side-channel case would require a suitable additional candidate and reviewed coding.

These are CVEs across multiple products, not four naturally occurring CVEs in each of three existing codebases. To retain the proposed three controlled codebases, use clearly labeled CVE-inspired scenario fixtures with traceable source evidence, or revise the apparatus to use multiple authentic project snapshots. Do not present a reimplementation as the original vulnerable product. Preserve the distinction between a recorded investigation and hand-authored evidence.

Two WeGIA cases could create learning transfer. Place them in different halves as above, avoid reusing identical snippets or corrective feedback, and inspect order effects in the pilot. The comparison is about evidence use, not memorization of a vendor version number.

Quiz Maker commercial-edition source access and YouTrack implementation evidence may be harder to obtain. Keep them provisional. If artifacts cannot be collected, replace them rather than inventing code or an investigation. Candidate reserves: CVE-2025-59016 (TYPO3 error/path disclosure, confidentiality), CVE-2025-52041 (ERPNext SQL injection, integrity), and CVE-2025-49222 (Mattermost upload boundary, integrity). Rebalance intended responses after any replacement.

## Sources and verification scope

- Original annotation inputs: TierA_File1_kappa_set2__Reese.xlsx / Cases and TierA_File1_kappa_set2_Annotated_v1_with_R20.xlsx / Cases. Per-case Excel row numbers and source identifiers are preserved in candidate_trials.json; workbook hashes and raw observations remain in library.json.
- Public upstream checks confirm usable starting evidence for Airflow table-name validation: https://github.com/apache/airflow/pull/47254
- WeGIA reflected XSS vendor advisory: https://github.com/LabRedesCefetRJ/WeGIA/security/advisories/GHSA-f4j2-mxwh-rfm7
- qBit Manage advisory describes the affected range, fix, and test resources: https://github.com/StuffAnThings/qbit_manage/security/advisories/GHSA-vh56-26wq-vvfv
- WeGIA upload advisory: https://github.com/LabRedesCefetRJ/WeGIA/security/advisories/GHSA-wj2c-237g-cgqp
- Other candidate descriptions and classifications are from the supplied workbook records and have not all received a fresh upstream verification. No exploit was run or vulnerable codebase deployed.

Next implementation work: construct the selected application scenarios and evidence trails, attach the existing verified IFC coding, and test the participant workflow. Original annotation review is accepted as complete. Proposed response answers still describe the planned scenarios; do not present unfinished deployment evidence or unrun pilots as completed work.
