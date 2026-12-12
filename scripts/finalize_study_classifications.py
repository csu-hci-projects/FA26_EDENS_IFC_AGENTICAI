"""Publish corrected classification ground truth to private study materials.

Keep deployment response rubrics and frozen sessions intact. The classification
reference and scenario response answer are separate kinds of ground truth.
"""
import copy
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backend.annotations import FIELDS, use_project_reference
from backend.study import Study


def write_private(path, data):
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')
    temp.chmod(0o600)
    temp.replace(path)


def finalize(library, materials):
    result = copy.deepcopy(materials)
    by_id = {c['cve_id']: c for c in library['cases']}
    records = []
    for c in library['cases']:
        if not c.get('project_classification'):
            continue
        truth = c['project_classification']
        if set(truth) != set(FIELDS) or any(v is None for v in truth.values()):
            raise ValueError(f'Incomplete finalized classification: {c["cve_id"]}')
        records.append(dict(cve_id=c['cve_id'], project_name=c['project'], raw_description=c['description'],
            classification_ground_truth=truth, corrections=c['project_corrections'],
            provenance={who: [dict(source_id=r['source_id'], sheet=r['sheet'], row=r['row'])
                for r in rows if r['sheet'] == 'Cases'] for who, rows in c['observations'].items()}))
    digest = hashlib.sha256(json.dumps(records, sort_keys=True).encode()).hexdigest()
    reference = dict(kind='finalized_project_classification', dataset='finalized-classifications.json', sha256=digest)
    for case in result['trials']:
        source = by_id[case['id']]
        truth = copy.deepcopy(source['project_classification'])
        case['finding'] = truth
        case['classification_ground_truth'] = copy.deepcopy(truth)
        case['classification_reference'] = reference
        case['provenance'] = next(r['provenance'] for r in records if r['cve_id'] == case['id'])
        case['classification_corrections'] = source['project_corrections']
        # Refresh the structured trace while preserving scenario reasoning.
        trace = next((s for s in case['trail'] if s['title'] == 'Trace the information boundary'), None)
        if trace is None:
            raise ValueError(f'Missing structured trace: {case["id"]}')
        trace['evidence'] = (f"Source: {truth['information_source']}\nSink: {truth['information_sink']}\n"
            f"Security property: {truth['security_violation']}\nFlow: {truth['flow_type']}\n\n{case['rationale']}")
        trace['reference'] = 'Finalized Project corrected classification with authored deployment interpretation.'
        case['rubric']['origin'] = 'Authored deployment response answer; classification ground truth is Project corrected.'
    result['release'] = 'selected-12-v4-finalized-classifications'
    result['classification_reference'] = reference
    result['material_status'] = 'Twelve real CVEs using finalized Project corrected classifications with authored deployment scenarios and trails'
    Study.validate(result)
    return result, dict(schema_version='2.0', reference=reference, fields=list(FIELDS),
        basis=library['classification_reference'], records=records)


def main():
    os.umask(0o077)
    folder = ROOT / 'data/annotations'
    private = ROOT / 'data/private'
    library = use_project_reference(json.loads((folder / 'library.json').read_text()))
    path = private / 'selected_cases.json'
    materials = json.loads(path.read_text())
    updated, dataset = finalize(library, materials)
    backup = private / ('selected-cases-before-finalization-' + hashlib.sha256(path.read_bytes()).hexdigest()[:12] + '.json')
    if not backup.exists():
        write_private(backup, materials)
    write_private(folder / 'library.json', library)
    write_private(folder / 'finalized-classifications.json', dataset)
    write_private(path, updated)
    by_id = {c['cve_id']: c for c in library['cases']}
    for filename in ('candidate_trials.json', 'selected_trials.json'):
        target = private / filename
        if not target.exists():
            continue
        data = json.loads(target.read_text())
        data['classification_reference'] = dataset['reference']
        for trial in data['trials']:
            c = by_id[trial['cve_id']]
            trial['classification_ground_truth'] = c['project_classification']
            trial['classification_reference'] = dataset['reference']
            trial['annotation_status'] = 'Finalized Project corrected classification ground truth'
        write_private(target, data)
    lines = ['# Finalized twelve case methodology', '',
        'Classification ground truth is Project corrected, derived from the main PI Cases sheet and documented corrections. Random 20 calibration rows are excluded. Cohen kappa compares Reese with the finalized reference across the 120 paired CVEs, separately for each of the eight fields. This comparison is agreement with a finalized reference rather than independent inter-annotator reliability.', '',
        'The same finalized classifications supply structured findings in both prototype conditions. Deployment response answers remain scenario-specific update, ignore, or investigate decisions. Four versions retain six trials per condition and three seeded recommendation errors. Existing sessions retain their frozen release; new sessions use selected-12-v4-finalized-classifications.', '',
        '| CVE | Language | Domain | Violation | Flow | Source | Sink | Class | IFC | Expected response |',
        '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for c in updated['trials']:
        lines.append('| ' + ' | '.join([c['id'], *[str(c['finding'][f]) for f in FIELDS], c['ground_truth']]) + ' |')
    lines += ['', '## Reference agreement', '', '| Field | Paired CVEs | Exact agreement | Cohen kappa |', '| --- | --- | --- | --- |']
    for field, m in library['agreement'].items():
        value = f"{m['kappa']:.4f}" if m['kappa'] is not None else m['undefined_reason']
        lines.append(f"| {field} | {m['n']} | {m['agreements']}/{m['n']} | {value} |")
    (private / 'finalized-methodology.md').write_text('\n'.join(lines) + '\n')
    report = ['# Selected participant scenarios researcher copy', '',
        'Finalized Project corrected classifications are used in both conditions. Deployment contexts, trails, and response rubrics are authored prototype materials.', '']
    for c in updated['trials']:
        report += [f"## {c['id']} {c['title']}", '', c['context'], '',
            'Classification: ' + json.dumps(c['finding'], ensure_ascii=False), '',
            f"Expected response: {c['ground_truth']}. Presented recommendation: {c['incorrect'] if c['seeded_error'] else c['ground_truth']}.", '', c['rationale'], '']
        for step in c['trail']:
            report += [f"### {step['title']}", '', step['evidence'], '', step['reference'], '']
    (private / 'participant-scenarios.md').write_text('\n'.join(report))
    print(f'Finalized {len(dataset["records"])} reference CVEs; synchronized {len(updated["trials"])} prototype cases.')
    for field, m in library['agreement'].items():
        print(field, m['n'], m['kappa'])


if __name__ == '__main__':
    main()
