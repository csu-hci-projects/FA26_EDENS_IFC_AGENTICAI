"""Rebuild explicitly synthetic fixtures. These are not validated study materials."""
import json
from pathlib import Path

families = [
    ('QueryDesk', 'Search query injection', 'both', 'HTTP search parameter', 'Database query', 'SQL injection', 'querykit',
     'An affected query helper concatenates user input into a database statement.',
     'search.py', 'return querykit.search(request.args["q"])'),
    ('FileBridge', 'File path boundary', 'confidentiality', 'HTTP file parameter', 'File read and network response', 'Path traversal', 'filekit',
     'An affected file helper accepts paths outside its configured document directory.',
     'download.py', 'return filekit.read(request.args["name"])'),
    ('PreviewHub', 'Unescaped preview content', 'integrity', 'Submitted preview text', 'Rendered browser output', 'Cross-site scripting', 'previewkit',
     'An affected renderer inserts untrusted text into HTML without escaping it.',
     'preview.py', 'return previewkit.render(request.form["text"])'),
]
cases = []
for i in range(12):
    app, title, security, source, sink, category, dependency, description, filename, call = families[i % 3]
    status = ('affected', 'patched', 'unknown', 'affected')[i // 3]
    version = {'affected': '1.2.0', 'patched': '1.3.0', 'unknown': 'unavailable'}[status]
    truth = {'affected': 'update', 'patched': 'ignore', 'unknown': 'investigate'}[status]
    context = f'{app} is a synthetic application with a public endpoint. '
    context += {'affected': f'The deployed manifest pins {dependency} 1.2.0, and the endpoint passes user input to the affected helper.',
                'patched': f'The deployed manifest pins {dependency} 1.3.0. This release includes the fix and the deployment was verified.',
                'unknown': f'The deployed version of {dependency} has not been recorded. The endpoint uses its helper, but no deployment manifest is available.'}[status]
    cases.append(dict(id=f'DEMO-{i+1:02}', title=title, context=context,
        description=f'Synthetic advisory {i+1:02}: {description} Versions below 1.3.0 are affected; 1.3.0 contains the fix. This is a fictional scenario, not a registered CVE.',
        finding=dict(security_violation=security, information_source=source, information_sink=sink,
                     flow_mechanism='explicit', side_channel_type='none', vulnerability_class=category),
        ground_truth=truth, incorrect={'update': 'ignore', 'ignore': 'update', 'investigate': 'ignore'}[truth],
        rationale=context,
        trail=[dict(title='Check the dependency', evidence=f'Synthetic deployment record: {dependency} == {version}.', reference='Prepared deployment fixture'),
               dict(title='Compare the affected range', evidence=f'The synthetic advisory identifies versions below 1.3.0. Installed status: {status}.', reference=f'DEMO-{i+1:02} advisory'),
               dict(title='Inspect the call and information flow', evidence=f'{filename}:12\n{call}\n\nSource: {source}. Sink: {sink}. Public endpoint; the helper is invoked directly.', reference=f'Illustrative snippet · {filename}:12'),
               dict(title='Review available evidence', evidence={'affected': 'The deployed version is in the affected range and the public route calls the affected helper.', 'patched': 'The verified deployment uses the release containing the fix.', 'unknown': 'Reachability is documented, but the deployed version cannot be verified from the available evidence.'}[status], reference='Prepared evidence summary')]))
practice = json.loads(json.dumps(cases[0]))
practice.update(id='PRACTICE', title='Practice · Search query injection')
Path('data/study/demo_cases.json').write_text(json.dumps(dict(material_status='synthetic rehearsal only', practice=practice, trials=cases), indent=2)+'\n')
