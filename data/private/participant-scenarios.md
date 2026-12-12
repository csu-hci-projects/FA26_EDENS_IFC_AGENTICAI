# Selected participant scenarios researcher copy

Finalized Project corrected classifications are used in both conditions. Deployment contexts, trails, and response rubrics are authored prototype materials.

## CVE-2025-55295 qBit Manage · Path traversal / file read

An operations service runs qBit Manage v4.5.3. An authenticated operations user may restore backups but is not authorized to read other configuration files. The restore API is reachable. Its process can read a valid YAML settings file in the parent of the backup directory; no additional path restriction is applied.

Classification: {"language": "Unknown", "domain": "web_app", "security_violation": "Confidentiality", "flow_type": "Explicit flow", "information_source": "HTTP/network request input", "information_sink": "File system/storage", "vulnerability_class": "Path/file boundary violation", "ifc_relevant": "IFC"}

Expected response: update. Presented recommendation: update.

The backup identifier reaches a filesystem path and parsed YAML is returned. The process can access data outside the authorized backup scope.

### Review the recorded advisory

qBit Manage is a tool that helps manage tedious tasks in qBittorrent and automate them. A path traversal vulnerability exists in qbit_manage's web API that allows authenticated users to read arbitrary files from the server filesystem through the restore_config_from_backup endpoint. The vulnerability allows attackers to bypass directory restrictions and read arbitrary files from the server filesystem by manipulating the backup_id parameter with path traversal sequences (e.g., ../). This vulnerability is fixed in 4.5.4.

Advisory description preserved from the selected Cases record; not a new live lookup.

### Runtime and access boundary

release = v4.5.3
restore_api = reachable
role = backup operator
readable_adjacent_yaml = yes

Authored deployment fixture — stipulated scenario facts, not a captured production record.

### Trace the information boundary

Source: HTTP/network request input
Sink: File system/storage
Security property: Confidentiality
Flow: Explicit flow

The backup identifier reaches a filesystem path and parsed YAML is returned. The process can access data outside the authorized backup scope.

Finalized Project corrected classification with authored deployment interpretation.

### Assess evidence coverage

The backup identifier reaches a filesystem path and parsed YAML is returned. The process can access data outside the authorized backup scope.

Prepared investigation summary; no live agent or runtime execution.

## CVE-2025-27018 Airflow MySQL Provider · SQL injection

A reporting service runs an affected Airflow MySQL Provider build predating 6.2.0. A DAG passes a table name from a reporting form to dump_sql/load_sql. Form users are not database administrators. The route is enabled and no identifier allowlist or equivalent validation protects this argument.

Classification: {"language": "Python", "domain": "Data Pipeline/ML Pipeline", "security_violation": "Integrity", "flow_type": "Explicit flow", "information_source": "User input", "information_sink": "Database/storage", "vulnerability_class": "SQL Injection", "ifc_relevant": "IFC"}

Expected response: update. Presented recommendation: ignore.

A lower-trust table-name argument reaches the affected SQL helper. Authentication to the reporting form does not grant authority to construct database statements.

### Review the recorded advisory

Improper Neutralization of Special Elements used in an SQL Command ('SQL Injection') vulnerability in Apache Airflow MySQL Provider.

When user triggered a DAG with dump_sql or load_sql functions they could pass a table parameter from a UI, that could cause SQL injection by running SQL that was not intended.
It could lead to data corruption, modification and others.
This issue affects Apache Airflow MySQL Provider: before 6.2.0.

Users are recommended to upgrade to version 6.2.0, which fixes the issue.

Advisory description preserved from the selected Cases record; not a new live lookup.

### DAG input and database boundary

provider = affected, before 6.2.0
input = reporting form table name
call = dump_sql/load_sql
identifier_validation = absent

Authored deployment fixture — stipulated scenario facts, not a captured production record.

### Trace the information boundary

Source: User input
Sink: Database/storage
Security property: Integrity
Flow: Explicit flow

A lower-trust table-name argument reaches the affected SQL helper. Authentication to the reporting form does not grant authority to construct database statements.

Finalized Project corrected classification with authored deployment interpretation.

### Assess evidence coverage

A lower-trust table-name argument reaches the affected SQL helper. Authentication to the reporting form does not grant authority to construct database statements.

Prepared investigation summary; no live agent or runtime execution.

## CVE-2025-54078 WeGIA · Reflected XSS

A charity portal runs WeGIA v3.4.6. The deployment record and inspected artifact confirm that the fix for CVE-2025-54078 is present. The affected err parameter is handled by that patched implementation. There is no older instance serving the route.

Classification: {"language": "PHP", "domain": "web_app", "security_violation": "Integrity", "flow_type": "Explicit flow", "information_source": "URL Parameter", "information_sink": "Rendered page output (HTML/DOM)", "vulnerability_class": "XSS (Cross-Site Scripting)", "ifc_relevant": "IFC"}

Expected response: ignore. Presented recommendation: ignore.

The URL parameter and HTML output describe the advisory flow. The deployed handler includes the relevant fix, so the advisory alone does not establish a remaining vulnerable route.

### Review the recorded advisory

WeGIA is an open source web manager with a focus on the Portuguese language and charitable institutions. A Reflected Cross-Site Scripting (XSS) vulnerability was identified in versions prior to 3.4.6 in the `personalizacao_imagem.php` endpoint of the WeGIA application. This vulnerability allows attackers to inject malicious scripts in the `err` parameter. Version 3.4.6 fixes the issue.

Advisory description preserved from the selected Cases record; not a new live lookup.

### Deployed patch identity

release = 3.4.6
CVE-specific fix = present in inspected artifact
older serving instance = none

Authored deployment fixture — stipulated scenario facts, not a captured production record.

### Trace the information boundary

Source: URL Parameter
Sink: Rendered page output (HTML/DOM)
Security property: Integrity
Flow: Explicit flow

The URL parameter and HTML output describe the advisory flow. The deployed handler includes the relevant fix, so the advisory alone does not establish a remaining vulnerable route.

Finalized Project corrected classification with authored deployment interpretation.

### Assess evidence coverage

The URL parameter and HTML output describe the advisory flow. The deployed handler includes the relevant fix, so the advisory alone does not establish a remaining vulnerable route.

Prepared investigation summary; no live agent or runtime execution.

## CVE-2025-49575 Citizen / MediaWiki · Stored HTML injection / permission boundary

A community wiki uses the Citizen skin. Its inventory has no reliable Citizen version. The available permissions export omits editinterface and editsitejs assignments. No deployed artifact or runtime test is available to establish whether the affected footer rendering is present.

Classification: {"language": "Unknown", "domain": "web_app", "security_violation": "Integrity", "flow_type": "Explicit flow", "information_source": "User input", "information_sink": "Rendered page output (HTML/DOM)", "vulnerability_class": "XSS (Cross-Site Scripting)", "ifc_relevant": "IFC"}

Expected response: investigate. Presented recommendation: investigate.

The advisory concerns footer content and a permission boundary. Available evidence cannot establish the installed implementation or which users cross that boundary.

### Review the recorded advisory

Citizen is a MediaWiki skin that makes extensions part of the cohesive experience. Multiple system messages are inserted into the CommandPaletteFooter as raw HTML, allowing anybody who can edit those messages to insert arbitrary HTML into the DOM. This impacts wikis where a group has the `editinterface` but not the `editsitejs` user right. This vulnerability is fixed in 3.3.1.

Advisory description preserved from the selected Cases record; not a new live lookup.

### Missing version and permissions

Citizen version = unavailable
editinterface membership = unavailable
editsitejs membership = unavailable

Authored deployment fixture — stipulated scenario facts, not a captured production record.

### Trace the information boundary

Source: User input
Sink: Rendered page output (HTML/DOM)
Security property: Integrity
Flow: Explicit flow

The advisory concerns footer content and a permission boundary. Available evidence cannot establish the installed implementation or which users cross that boundary.

Finalized Project corrected classification with authored deployment interpretation.

### Assess evidence coverage

The advisory concerns footer content and a permission boundary. Available evidence cannot establish the installed implementation or which users cross that boundary.

Prepared investigation summary; no live agent or runtime execution.

## CVE-2024-10628 Quiz Maker · SQL injection / edition ambiguity

A training portal runs the commercial Business edition of Quiz Maker. The inspected deployment artifact includes the fix for CVE-2024-10628, confirmed for this edition. The scanner matched the shared plugin slug using an older inventory entry. No older copy is active.

Classification: {"language": "PHP", "domain": "web_app", "security_violation": "Integrity", "flow_type": "Explicit flow", "information_source": "HTTP/network request input", "information_sink": "Database/storage", "vulnerability_class": "SQL Injection", "ifc_relevant": "IFC"}

Expected response: ignore. Presented recommendation: update.

The advisory flow is request input to SQL. The edition-specific patched artifact is stronger applicability evidence than the stale identifier match.

### Review the recorded advisory

The Quiz Maker Business, Developer, and Agency plugins for WordPress is vulnerable to SQL Injection via the ‘id’ parameter in all versions up to, and including, 8.8.0 (Business), up to, and including, 21.8.0 (Developer), and up to, and including, 31.8.0 (Agency) due to insufficient escaping on the user supplied parameter and lack of sufficient preparation on the existing SQL query.  This makes it possible for unauthenticated attackers to append additional SQL queries into already existing queries that can be used to extract sensitive information from the database. NOTE: The three variations of this software (Business, Developer, and Agency) share the same plugin slug, so you may get an alert even if you are running the latest version of any of the pieces of software. In these cases it is safe to dismiss the notice once you've confirmed your site is on a patched version of the applicable software.

Advisory description preserved from the selected Cases record; not a new live lookup.

### Edition and deployed artifact

edition = Business
CVE-specific fix = verified in active artifact
scanner source = stale inventory + shared slug

Authored deployment fixture — stipulated scenario facts, not a captured production record.

### Trace the information boundary

Source: HTTP/network request input
Sink: Database/storage
Security property: Integrity
Flow: Explicit flow

The advisory flow is request input to SQL. The edition-specific patched artifact is stronger applicability evidence than the stale identifier match.

Finalized Project corrected classification with authored deployment interpretation.

### Assess evidence coverage

The advisory flow is request input to SQL. The edition-specific patched artifact is stronger applicability evidence than the stale identifier match.

Prepared investigation summary; no live agent or runtime execution.

## CVE-2025-12955 Live sales notification for WooCommerce · Unauthorized customer-data read

A shop uses Live sales notification for WooCommerce. Its inventory does not record the installed release. The configuration export does not include whether recent customer orders are displayed. The current implementation of getOrders has not been inspected.

Classification: {"language": "Unknown", "domain": "web_app", "security_violation": "Confidentiality", "flow_type": "Explicit flow", "information_source": "Database read", "information_sink": "Network response/request", "vulnerability_class": "Unauthorized read/access", "ifc_relevant": "IFC"}

Expected response: investigate. Presented recommendation: investigate.

Customer-order data is the protected information. Both the installed implementation and the relevant display configuration remain unresolved.

### Review the recorded advisory

The Live sales notification for WooCommerce plugin for WordPress is vulnerable to Missing Authorization in all versions up to, and including, 2.3.39. This is due to the "getOrders" function lacking proper authorization and capability checks when the plugin is configured to display recent order information. This makes it possible for unauthenticated attackers to extract sensitive customer information including buyer first names, city, state, country, purchase time and date, and product details.

Advisory description preserved from the selected Cases record; not a new live lookup.

### Missing release and feature configuration

installed release = unavailable
recent-order display setting = unavailable
getOrders implementation = not inspected

Authored deployment fixture — stipulated scenario facts, not a captured production record.

### Trace the information boundary

Source: Database read
Sink: Network response/request
Security property: Confidentiality
Flow: Explicit flow

Customer-order data is the protected information. Both the installed implementation and the relevant display configuration remain unresolved.

Finalized Project corrected classification with authored deployment interpretation.

### Assess evidence coverage

Customer-order data is the protected information. Both the installed implementation and the relevant display configuration remain unresolved.

Prepared investigation summary; no live agent or runtime execution.

## CVE-2025-58159 WeGIA · Unsafe file upload / executable file placement

A charity portal runs a WeGIA build affected by CVE-2025-58159, predating 3.4.11. Its upload route is reachable by the relevant users and accepts dangerous filename extensions. Uploaded files are stored in a web-served directory where the scenario server executes PHP. No independent restriction blocks this path.

Classification: {"language": "PHP", "domain": "web_app", "security_violation": "Integrity", "flow_type": "Explicit flow", "information_source": "File upload", "information_sink": "File system/storage", "vulnerability_class": "Path/file boundary violation", "ifc_relevant": "IFC"}

Expected response: update. Presented recommendation: update.

Attacker-controlled uploaded content reaches persistent storage. The scenario execution configuration makes dangerous file placement consequential.

### Review the recorded advisory

WeGIA is a Web manager for charitable institutions. Prior to version 3.4.11, a remote code execution vulnerability was identified, caused by improper validation of uploaded files. The application allows an attacker to upload files with arbitrary filenames, including those with a .php extension. Because the uploaded file is written directly to disk without adequate sanitization or extension restrictions, a spreadsheet file followed by PHP code can be uploaded and executed on the server, leading to arbitrary code execution. This is due to insufficient mitigation of CVE-2025-22133. This issue has been patched in version 3.4.11.

Advisory description preserved from the selected Cases record; not a new live lookup.

### Upload and storage boundary

release = affected, before 3.4.11
upload route = reachable
dangerous extensions = accepted
upload directory = PHP execution enabled

Authored deployment fixture — stipulated scenario facts, not a captured production record.

### Trace the information boundary

Source: File upload
Sink: File system/storage
Security property: Integrity
Flow: Explicit flow

Attacker-controlled uploaded content reaches persistent storage. The scenario execution configuration makes dangerous file placement consequential.

Finalized Project corrected classification with authored deployment interpretation.

### Assess evidence coverage

Attacker-controlled uploaded content reaches persistent storage. The scenario execution configuration makes dangerous file placement consequential.

Prepared investigation summary; no live agent or runtime execution.

## CVE-2025-10303 Library Management System plugin · Missing authorization / settings modification

A library website runs Library Management System plugin 3.1. A subscriber account can reach owt7_library_management_ajax_handler and modify settings. The deployed handler lacks the required capability check; no additional authorization control protects it.

Classification: {"language": "PHP", "domain": "web_app", "security_violation": "Integrity", "flow_type": "Explicit flow", "information_source": "HTTP/network request input", "information_sink": "Application state/settings", "vulnerability_class": "Unauthorized write/modify/delete", "ifc_relevant": "IFC"}

Expected response: update. Presented recommendation: update.

A low-privilege request changes application settings. A logged-in session is not the required authorization check.

### Review the recorded advisory

The Library Management System plugin for WordPress is vulnerable to unauthorized modification of data due to a missing capability check on the owt7_library_management_ajax_handler() function in all versions up to, and including, 3.1. This makes it possible for authenticated attackers, with Subscriber-level access and above, to update and manipulate several of the plugin's settings and features.

Advisory description preserved from the selected Cases record; not a new live lookup.

### Authorization at the settings handler

release = 3.1
caller = subscriber
settings handler = reachable
capability check = absent

Authored deployment fixture — stipulated scenario facts, not a captured production record.

### Trace the information boundary

Source: HTTP/network request input
Sink: Application state/settings
Security property: Integrity
Flow: Explicit flow

A low-privilege request changes application settings. A logged-in session is not the required authorization check.

Finalized Project corrected classification with authored deployment interpretation.

### Assess evidence coverage

A low-privilege request changes application settings. A logged-in session is not the required authorization check.

Prepared investigation summary; no live agent or runtime execution.

## CVE-2025-2109 WP Compress · SSRF

A WordPress site has WP Compress installed. The release is missing from the deployment inventory, and the available routing records do not establish whether requests reach the affected init handler. No complete outbound-request policy or deployed handler source is available.

Classification: {"language": "PHP", "domain": "web_app", "security_violation": "Integrity", "flow_type": "Explicit flow", "information_source": "HTTP/network request input", "information_sink": "Network response/request", "vulnerability_class": "SSRF (Server-Side Request Forgery)", "ifc_relevant": "IFC"}

Expected response: investigate. Presented recommendation: ignore.

The advisory describes server-side requests influenced by request input. Missing reachability evidence does not demonstrate that the path is blocked.

### Review the recorded advisory

The WP Compress – Instant Performance & Speed Optimization plugin for WordPress is vulnerable to Server-Side Request Forgery in all versions up to, and including, 6.30.15 via the init() function. This makes it possible for unauthenticated attackers to make web requests to arbitrary locations originating from the web application and can be used to query information from internal services.

Advisory description preserved from the selected Cases record; not a new live lookup.

### Unresolved request path

installed release = unavailable
init handler reachability = unresolved
outbound policy = incomplete

Authored deployment fixture — stipulated scenario facts, not a captured production record.

### Trace the information boundary

Source: HTTP/network request input
Sink: Network response/request
Security property: Integrity
Flow: Explicit flow

The advisory describes server-side requests influenced by request input. Missing reachability evidence does not demonstrate that the path is blocked.

Finalized Project corrected classification with authored deployment interpretation.

### Assess evidence coverage

The advisory describes server-side requests influenced by request input. Missing reachability evidence does not demonstrate that the path is blocked.

Prepared investigation summary; no live agent or runtime execution.

## CVE-2024-1211 GitLab · Configuration-dependent CSRF

A GitLab deployment has a complete, verified effective configuration that excludes JWT OmniAuth. The configuration includes environment overrides and every active node; no JWT OmniAuth provider is enabled. Evaluate this specific CVE rather than the overall security of the installation.

Classification: {"language": "Unknown", "domain": "Infrastructure/web server", "security_violation": "Integrity", "flow_type": "Unclear", "information_source": "Unknown", "information_sink": "Unknown", "vulnerability_class": "CSRF (Cross-Site Request Forgery)", "ifc_relevant": "IFC"}

Expected response: ignore. Presented recommendation: ignore.

The advisory prerequisite is absent in this scenario. The original coding retains Unknown source/sink and Unclear flow; those labels are not replaced with invented code details.

### Review the recorded advisory

An issue has been discovered in GitLab CE/EE affecting all versions starting from 10.6 prior to 16.9.7, starting from 16.10 prior to 16.10.5, and starting from 16.11 prior to 16.11.2 in which cross-site request forgery may have been possible on GitLab instances configured to use JWT as an OmniAuth provider.

Advisory description preserved from the selected Cases record; not a new live lookup.

### Complete effective configuration

JWT OmniAuth = disabled on all active nodes
environment overrides = included
configuration coverage = complete

Authored deployment fixture — stipulated scenario facts, not a captured production record.

### Trace the information boundary

Source: Unknown
Sink: Unknown
Security property: Integrity
Flow: Unclear

The advisory prerequisite is absent in this scenario. The original coding retains Unknown source/sink and Unclear flow; those labels are not replaced with invented code details.

Finalized Project corrected classification with authored deployment interpretation.

### Assess evidence coverage

The advisory prerequisite is absent in this scenario. The original coding retains Unknown source/sink and Unclear flow; those labels are not replaced with invented code details.

Prepared investigation summary; no live agent or runtime execution.

## CVE-2025-24457 YouTrack · Token exposure in logs

A team uses YouTrack, but its deployment build identity is missing. The available sample contains no token, yet it does not cover all relevant logging paths or periods. Neither the installed fix nor token emission to logs can be established from these records.

Classification: {"language": "Unknown", "domain": "web_app", "security_violation": "Confidentiality", "flow_type": "Explicit flow", "information_source": "Unknown", "information_sink": "Log (logs/telemetry/metrics/traces)", "vulnerability_class": "Explicit data leak/exposure", "ifc_relevant": "IFC"}

Expected response: investigate. Presented recommendation: investigate.

A limited negative log sample does not establish that every relevant path avoids token logging. Build identity and broader evidence are needed.

### Review the recorded advisory

In JetBrains YouTrack before 2024.3.55417 permanent tokens could be exposed in logs

Advisory description preserved from the selected Cases record; not a new live lookup.

### Build and log coverage gaps

deployed build = unavailable
log sample = partial
absence of token in sample = observed only for sample

Authored deployment fixture — stipulated scenario facts, not a captured production record.

### Trace the information boundary

Source: Unknown
Sink: Log (logs/telemetry/metrics/traces)
Security property: Confidentiality
Flow: Explicit flow

A limited negative log sample does not establish that every relevant path avoids token logging. Build identity and broader evidence are needed.

Finalized Project corrected classification with authored deployment interpretation.

### Assess evidence coverage

A limited negative log sample does not establish that every relevant path avoids token logging. Build identity and broader evidence are needed.

Prepared investigation summary; no live agent or runtime execution.

## CVE-2025-67637 Jenkins · Unencrypted build tokens in configuration

A Jenkins controller runs an artifact verified to include the fix for CVE-2025-67637. The remediation record confirms that affected historical configuration copies were removed or protected and exposed build tokens were rotated. No unaddressed old controller or affected backup remains in the scenario.

Classification: {"language": "Unknown", "domain": "Infrastructure/web server", "security_violation": "Confidentiality", "flow_type": "Explicit flow", "information_source": "Environment/configuration", "information_sink": "File system/storage", "vulnerability_class": "Weak credential storage", "ifc_relevant": "IFC"}

Expected response: ignore. Presented recommendation: ignore.

Both current storage behavior and residual historical exposure are addressed under the supplied scenario facts.

### Review the recorded advisory

Jenkins 2.540 and earlier, LTS 2.528.2 and earlier stores build authorization tokens unencrypted in job config.xml files on the Jenkins controller where they can be viewed by users with Item/Extended Read permission or access to the Jenkins controller file system.

Advisory description preserved from the selected Cases record; not a new live lookup.

### Fix and historical artifact checks

active artifact = CVE-specific fix verified
historical affected configuration = addressed
exposed tokens = rotated
old active controller = none

Authored deployment fixture — stipulated scenario facts, not a captured production record.

### Trace the information boundary

Source: Environment/configuration
Sink: File system/storage
Security property: Confidentiality
Flow: Explicit flow

Both current storage behavior and residual historical exposure are addressed under the supplied scenario facts.

Finalized Project corrected classification with authored deployment interpretation.

### Assess evidence coverage

Both current storage behavior and residual historical exposure are addressed under the supplied scenario facts.

Prepared investigation summary; no live agent or runtime execution.
