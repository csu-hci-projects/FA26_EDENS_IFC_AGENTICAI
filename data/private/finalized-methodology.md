# Finalized twelve case methodology

Classification ground truth is Project corrected, derived from the main PI Cases sheet and documented corrections. Random 20 calibration rows are excluded. Cohen kappa compares Reese with the finalized reference across the 120 paired CVEs, separately for each of the eight fields. This comparison is agreement with a finalized reference rather than independent inter-annotator reliability.

The same finalized classifications supply structured findings in both prototype conditions. Deployment response answers remain scenario-specific update, ignore, or investigate decisions. Four versions retain six trials per condition and three seeded recommendation errors. Existing sessions retain their frozen release; new sessions use selected-12-v4-finalized-classifications.

| CVE | Language | Domain | Violation | Flow | Source | Sink | Class | IFC | Expected response |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CVE-2025-55295 | Unknown | web_app | Confidentiality | Explicit flow | HTTP/network request input | File system/storage | Path/file boundary violation | IFC | update |
| CVE-2025-27018 | Python | Data Pipeline/ML Pipeline | Integrity | Explicit flow | User input | Database/storage | SQL Injection | IFC | update |
| CVE-2025-54078 | PHP | web_app | Integrity | Explicit flow | URL Parameter | Rendered page output (HTML/DOM) | XSS (Cross-Site Scripting) | IFC | ignore |
| CVE-2025-49575 | Unknown | web_app | Integrity | Explicit flow | User input | Rendered page output (HTML/DOM) | XSS (Cross-Site Scripting) | IFC | investigate |
| CVE-2024-10628 | PHP | web_app | Integrity | Explicit flow | HTTP/network request input | Database/storage | SQL Injection | IFC | ignore |
| CVE-2025-12955 | Unknown | web_app | Confidentiality | Explicit flow | Database read | Network response/request | Unauthorized read/access | IFC | investigate |
| CVE-2025-58159 | PHP | web_app | Integrity | Explicit flow | File upload | File system/storage | Path/file boundary violation | IFC | update |
| CVE-2025-10303 | PHP | web_app | Integrity | Explicit flow | HTTP/network request input | Application state/settings | Unauthorized write/modify/delete | IFC | update |
| CVE-2025-2109 | PHP | web_app | Integrity | Explicit flow | HTTP/network request input | Network response/request | SSRF (Server-Side Request Forgery) | IFC | investigate |
| CVE-2024-1211 | Unknown | Infrastructure/web server | Integrity | Unclear | Unknown | Unknown | CSRF (Cross-Site Request Forgery) | IFC | ignore |
| CVE-2025-24457 | Unknown | web_app | Confidentiality | Explicit flow | Unknown | Log (logs/telemetry/metrics/traces) | Explicit data leak/exposure | IFC | investigate |
| CVE-2025-67637 | Unknown | Infrastructure/web server | Confidentiality | Explicit flow | Environment/configuration | File system/storage | Weak credential storage | IFC | ignore |

## Reference agreement

| Field | Paired CVEs | Exact agreement | Cohen kappa |
| --- | --- | --- | --- |
| language | 120 | 116/120 | 0.9220 |
| domain | 120 | 115/120 | 0.9227 |
| security_violation | 120 | 117/120 | 0.9192 |
| flow_type | 120 | 117/120 | 0.9231 |
| information_source | 120 | 113/120 | 0.9249 |
| information_sink | 120 | 112/120 | 0.9221 |
| vulnerability_class | 120 | 112/120 | 0.9242 |
| ifc_relevant | 120 | 119/120 | 0.9289 |
