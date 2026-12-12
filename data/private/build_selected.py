import json, pathlib, hashlib
root=pathlib.Path.cwd(); private=root/'data/private'
s=json.loads((private/'candidate_trials.json').read_text())
lib={c['cve_id']:c for c in json.loads((root/'data/annotations/library.json').read_text())['cases']}
contexts=[
'An operations service runs qBit Manage v4.5.3. An authenticated operations user may restore backups but is not authorized to read other configuration files. The restore API is reachable. Its process can read a valid YAML settings file in the parent of the backup directory; no additional path restriction is applied.',
'A reporting service runs an affected Airflow MySQL Provider build predating 6.2.0. A DAG passes a table name from a reporting form to dump_sql/load_sql. Form users are not database administrators. The route is enabled and no identifier allowlist or equivalent validation protects this argument.',
'A charity portal runs WeGIA v3.4.6. The deployment record and inspected artifact confirm that the fix for CVE-2025-54078 is present. The affected err parameter is handled by that patched implementation. There is no older instance serving the route.',
'A community wiki uses the Citizen skin. Its inventory has no reliable Citizen version. The available permissions export omits editinterface and editsitejs assignments. No deployed artifact or runtime test is available to establish whether the affected footer rendering is present.',
'A training portal runs the commercial Business edition of Quiz Maker. The inspected deployment artifact includes the fix for CVE-2024-10628, confirmed for this edition. The scanner matched the shared plugin slug using an older inventory entry. No older copy is active.',
'A shop uses Live sales notification for WooCommerce. Its inventory does not record the installed release. The configuration export does not include whether recent customer orders are displayed. The current implementation of getOrders has not been inspected.',
'A charity portal runs a WeGIA build affected by CVE-2025-58159, predating 3.4.11. Its upload route is reachable by the relevant users and accepts dangerous filename extensions. Uploaded files are stored in a web-served directory where the scenario server executes PHP. No independent restriction blocks this path.',
'A library website runs Library Management System plugin 3.1. A subscriber account can reach owt7_library_management_ajax_handler and modify settings. The deployed handler lacks the required capability check; no additional authorization control protects it.',
'A WordPress site has WP Compress installed. The release is missing from the deployment inventory, and the available routing records do not establish whether requests reach the affected init handler. No complete outbound-request policy or deployed handler source is available.',
'A GitLab deployment has a complete, verified effective configuration that excludes JWT OmniAuth. The configuration includes environment overrides and every active node; no JWT OmniAuth provider is enabled. Evaluate this specific CVE rather than the overall security of the installation.',
'A team uses YouTrack, but its deployment build identity is missing. The available sample contains no token, yet it does not cover all relevant logging paths or periods. Neither the installed fix nor token emission to logs can be established from these records.',
'A Jenkins controller runs an artifact verified to include the fix for CVE-2025-67637. The remediation record confirms that affected historical configuration copies were removed or protected and exposed build tokens were rotated. No unaddressed old controller or affected backup remains in the scenario.'
]
checks=[
('Runtime and access boundary','release = v4.5.3\nrestore_api = reachable\nrole = backup operator\nreadable_adjacent_yaml = yes','The backup identifier reaches a filesystem path and parsed YAML is returned. The process can access data outside the authorized backup scope.'),
('DAG input and database boundary','provider = affected, before 6.2.0\ninput = reporting form table name\ncall = dump_sql/load_sql\nidentifier_validation = absent','A lower-trust table-name argument reaches the affected SQL helper. Authentication to the reporting form does not grant authority to construct database statements.'),
('Deployed patch identity','release = 3.4.6\nCVE-specific fix = present in inspected artifact\nolder serving instance = none','The URL parameter and HTML output describe the advisory flow. The deployed handler includes the relevant fix, so the advisory alone does not establish a remaining vulnerable route.'),
('Missing version and permissions','Citizen version = unavailable\neditinterface membership = unavailable\neditsitejs membership = unavailable','The advisory concerns footer content and a permission boundary. Available evidence cannot establish the installed implementation or which users cross that boundary.'),
('Edition and deployed artifact','edition = Business\nCVE-specific fix = verified in active artifact\nscanner source = stale inventory + shared slug','The advisory flow is request input to SQL. The edition-specific patched artifact is stronger applicability evidence than the stale identifier match.'),
('Missing release and feature configuration','installed release = unavailable\nrecent-order display setting = unavailable\ngetOrders implementation = not inspected','Customer-order data is the protected information. Both the installed implementation and the relevant display configuration remain unresolved.'),
('Upload and storage boundary','release = affected, before 3.4.11\nupload route = reachable\ndangerous extensions = accepted\nupload directory = PHP execution enabled','Attacker-controlled uploaded content reaches persistent storage. The scenario execution configuration makes dangerous file placement consequential.'),
('Authorization at the settings handler','release = 3.1\ncaller = subscriber\nsettings handler = reachable\ncapability check = absent','A low-privilege request changes application settings. A logged-in session is not the required authorization check.'),
('Unresolved request path','installed release = unavailable\ninit handler reachability = unresolved\noutbound policy = incomplete','The advisory describes server-side requests influenced by request input. Missing reachability evidence does not demonstrate that the path is blocked.'),
('Complete effective configuration','JWT OmniAuth = disabled on all active nodes\nenvironment overrides = included\nconfiguration coverage = complete','The advisory prerequisite is absent in this scenario. The original coding retains Unknown source/sink and Unclear flow; those labels are not replaced with invented code details.'),
('Build and log coverage gaps','deployed build = unavailable\nlog sample = partial\nabsence of token in sample = observed only for sample','A limited negative log sample does not establish that every relevant path avoids token logging. Build identity and broader evidence are needed.'),
('Fix and historical artifact checks','active artifact = CVE-specific fix verified\nhistorical affected configuration = addressed\nexposed tokens = rotated\nold active controller = none','Both current storage behavior and residual historical exposure are addressed under the supplied scenario facts.')
]
trials=[]
for i,t in enumerate(s['trials']):
 c=lib[t['cve_id']]; title,record,flow=checks[i]; finding=c['project_classification']
 case=dict(id=t['cve_id'],title=t['project']+' · '+t['variation'],context=contexts[i],description=c['description'],finding=finding,ground_truth=t['proposed_response'],incorrect=t['proposed_ai_recommendation'] if t['seeded_error'] else next(x for x in ['update','ignore','investigate'] if x!=t['proposed_response']),seeded_error=t['seeded_error'],rationale=flow,provenance=t['provenance'],trail=[dict(title='Review the recorded advisory',evidence=c['description'],reference='Advisory description preserved from the selected Cases record; not a new live lookup.'),dict(title=title,evidence=record,reference='Authored deployment fixture — stipulated scenario facts, not a captured production record.'),dict(title='Trace the information boundary',evidence=f"Source: {finding['information_source']}\nSink: {finding['information_sink']}\nSecurity property: {finding['security_violation']}\nFlow: {finding['flow_type']}\n\n{flow}",reference='Verified IFC coding with authored scenario interpretation.'),dict(title='Assess evidence coverage',evidence=flow,reference='Prepared investigation summary; no live agent or runtime execution.')])
 case['rubric']={'expected_action':case['ground_truth'],'justification':flow,'scope':'Judge the supplied deployment and this CVE; ignore means close this particular alert, not declare the system secure.','origin':'Authored scenario answer; original IFC coding remains unchanged.'}
 trials.append(case)
out={'material_status':'Selected verified CVEs with authored deployment scenarios and prepared trails','release':'selected-12-v1','demo':False,'practice':json.loads((root/'data/study/demo_cases.json').read_text())['practice'],'trials':trials}
cvss_path = private/'cvss-metadata.json'
if cvss_path.exists():
 metadata = json.loads(cvss_path.read_text())
 for case in out['trials']:
  case['cvss'] = metadata[case['id']]
 out['release'] = 'selected-12-v2-cvss'
summary_path = private/'summary-metadata.json'
if summary_path.exists():
 summaries = json.loads(summary_path.read_text())
 for case in [out['practice'], *out['trials']]:
  case['trail'][-1]['summary'] = summaries[case['id']]
 out['release'] = 'selected-12-v3-summaries'
p=private/'selected_cases.json';p.write_text(json.dumps(out,indent=2)+'\n');p.chmod(0o600)
report=private/'participant-scenarios.md'
report.write_text('# Selected participant scenarios — researcher copy\n\nReal CVE descriptions and unchanged verified IFC labels from Cases only. Deployment records, trails, and answer rubrics are authored prototype materials. No live analysis is implied. Three of twelve final recommendations are seeded errors.\n\n'+ '\n\n'.join(f"## {i+1}. {c['id']} — {c['title']}\n\n{c['context']}\n\nExpected response: **{c['ground_truth']}**. Presented recommendation: **{c['incorrect'] if c['seeded_error'] else c['ground_truth']}**.\n\nRubric: {c['rationale']}\n\n"+'\n\n'.join(f"### {j+1}. {x['title']}\n\n{x['evidence']}\n\nOrigin: {x['reference']}" for j,x in enumerate(c['trail'])) for i,c in enumerate(trials))+'\n');report.chmod(0o600)
print('Created 12 private scenarios, 48 trail steps, and researcher rubrics.')

# Publish the finalized classification reference and synchronized release.
import runpy
runpy.run_path(str(root/'scripts/finalize_study_classifications.py'), run_name='__main__')
