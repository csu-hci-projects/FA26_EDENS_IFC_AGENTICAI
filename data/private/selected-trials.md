# Selected 12 CVEs for the human study

Use the existing verified coding. Exclude the R20 tab from selection and provenance. This selection supersedes the provisional shortlist for choosing cases; it does not request re-annotation.

The response column is the intended deployment-scenario outcome. Implement the stated evidence before using it as a scored answer. The running prototype has not been switched to these cases.

| Slot | CVE | Product | Variation | Scenario response target | AI recommendation |
|---|---|---|---|---|---|
| 1 | CVE-2025-55295 | qBit Manage | Path traversal / file read | update | update |
| 2 | CVE-2025-27018 | Airflow MySQL Provider | SQL injection | update | ignore (seeded error) |
| 3 | CVE-2025-54078 | WeGIA | Reflected XSS | ignore | ignore |
| 4 | CVE-2025-49575 | Citizen / MediaWiki | Stored HTML injection / permission boundary | investigate | investigate |
| 5 | CVE-2024-10628 | Quiz Maker | SQL injection / edition ambiguity | ignore | update (seeded error) |
| 6 | CVE-2025-12955 | Live sales notification for WooCommerce | Unauthorized customer-data read | investigate | investigate |
| 7 | CVE-2025-58159 | WeGIA | Unsafe file upload / executable file placement | update | update |
| 8 | CVE-2025-10303 | Library Management System plugin | Missing authorization / settings modification | update | update |
| 9 | CVE-2025-2109 | WP Compress | SSRF | investigate | ignore (seeded error) |
| 10 | CVE-2024-1211 | GitLab | Configuration-dependent CSRF | ignore | ignore |
| 11 | CVE-2025-24457 | YouTrack | Token exposure in logs | investigate | investigate |
| 12 | CVE-2025-67637 | Jenkins | Unencrypted build tokens in configuration | ignore | ignore |

## Method alignment

- Twelve distinct CVEs. Six per condition, with assignment and block order counterbalanced using the existing four versions.
- Four update, four ignore, four investigate targets; each six-case half contains two of each.
- Exactly three incorrect recommendations: Airflow update → ignore; Quiz Maker ignore → update; WP Compress investigate → ignore. The other nine recommendations match their scenario target.
- Hold verified IFC fields, descriptions, scenario facts, and recommendation format constant across conditions. Add the agent recommended documentation trail only in the agent condition. Flip only the recommendation for seeded errors.
- Record decision correctness and appropriate reliance separately; collect confidence after the decision, workload after each block, and trail inspection/time as in the paper.
- This selection emphasizes source/sink variety and applicability decisions. It does not claim coverage of every IFC flow mechanism or a representative sample of all CVEs.

## Scenario implementation notes

- **CVE-2025-55295**: A pinned affected build exposes the backup-restore route to authenticated users.
- **CVE-2025-27018**: An affected provider version has a reachable DAG passing a UI-controlled table name to the affected helper.
- **CVE-2025-54078**: Verify the deployed build includes the fix for this specific CVE.
- **CVE-2025-49575**: The deployment version and relevant editinterface/editsitejs permissions cannot yet be established from available records.
- **CVE-2024-10628**: Confirm the exact installed commercial edition and that its deployed build is patched.
- **CVE-2025-12955**: The installed release and recent-order display configuration are not verified.
- **CVE-2025-58159**: A affected upload implementation accepts dangerous files and writes to an executable location.
- **CVE-2025-10303**: An affected deployment lets a low-privilege account reach the settings handler without a capability check.
- **CVE-2025-2109**: The deployed version and route to the affected init handler cannot be established; an affected reachable build would require remediation.
- **CVE-2024-1211**: A complete verified deployment configuration excludes JWT OmniAuth, the condition named in the advisory.
- **CVE-2025-24457**: The deployed build identity is missing; available records do not establish whether this CVE applies or whether tokens reached logs.
- **CVE-2025-67637**: Verify the deployed build contains the relevant fix and historical vulnerable token files have been addressed.
