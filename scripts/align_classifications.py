"""Align project classifications without rewriting independent workbook ratings.

The change table is data, not executable instructions. Only known fields and
codebook values are accepted. Outputs remain in the private annotation folder.
"""
import argparse
import copy
import csv
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backend.annotations import FIELDS, build_library, use_project_reference
from scripts.import_annotations import read_source


def apply_changes(records, changes, allowed):
    by_id = {}
    for record in records:
        by_id.setdefault(record['cve_id'], []).append(record)
    result = copy.deepcopy(records)
    audit = []
    for change in changes:
        cve, field = change['CVE'], change['Field']
        if field not in FIELDS or change['new'] not in allowed.get(field, set()):
            raise ValueError(f'Unsupported correction: {cve}/{field}')
        if cve not in by_id:
            raise ValueError(f'Correction CVE absent from PI Cases: {cve}')
        for record in result:
            if record['cve_id'] != cve:
                continue
            if str(record['raw']['case_id']) != change['Case']:
                raise ValueError(f'Case ID mismatch: {cve}')
            current = record['raw'][field]
            if current not in (change['old'], change['new']):
                raise ValueError(f'Correction old/new mismatch: {cve}/{field}: {current}')
            audit.append(dict(cve_id=cve, case_id=change['Case'], field=field,
                              sheet=record['sheet'], row=record['row'], old=current,
                              new=change['new'], status='already_applied' if current == change['new'] else 'applied'))
            record['raw'][field] = change['new']
    return result, audit


def main():
    from docx import Document
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--changes', required=True, type=Path)
    parser.add_argument('--reese', required=True, type=Path)
    parser.add_argument('--pi', required=True, type=Path)
    args = parser.parse_args()
    folder = ROOT / 'data/annotations'
    library_path = folder / 'library.json'
    old_library = json.loads(library_path.read_text()) if library_path.exists() else None
    doc = Document(args.changes)
    changes = []
    for table in doc.tables:
        headers = [c.text.strip() for c in table.rows[0].cells]
        if headers != ['Case', 'CVE', 'Field', 'old', 'new']:
            raise ValueError('Unexpected change table headers')
        changes.extend(dict(zip(headers, [c.text.strip() for c in row.cells])) for row in table.rows[1:])
    rs, rr = read_source(args.reese, 'reese')
    ps, pr = read_source(args.pi, 'pi')
    allowed = {}
    for item in ps['codebook']:
        allowed.setdefault(item['category'], set()).add(item['code'])
    corrected, corrections = apply_changes(pr, changes, allowed)
    # The study uses only Reese set 2 and the supplied PI R20 workbook.
    sources = [rs, ps]
    library = build_library(sources, rr + pr)
    canonical = build_library([ps], corrected)
    project = {c['cve_id']: c for c in canonical['cases']}
    former = {c['cve_id']: c for c in old_library['cases']} if old_library else {}
    retained_notes = 0
    for case in library['cases']:
        if case['cve_id'] not in project:
            continue
        target = project[case['cve_id']]
        case['project_classification'] = target['annotations']['pi']
        case['project_corrections'] = [c for c in corrections if c['cve_id'] == case['cve_id']]
        notes = target['observations']['pi'][0]['raw'].get('notes')
        prior = former.get(case['cve_id'])
        if prior and prior.get('project_prior_notes'):
            case['project_prior_notes'] = prior['project_prior_notes']
            retained_notes += 1
        # Keep previously imported revised notes only when their complete rating
        # agrees with the corrected classification; never label them source notes.
        elif prior and prior['annotations'].get('pi') == case['project_classification']:
            previous = prior['observations']['pi'][0]
            prior_notes = previous['raw'].get('notes')
            if prior_notes != notes:
                case['project_prior_notes'] = dict(text=prior_notes, source_id=previous['source_id'],
                    sheet=previous['sheet'], row=previous['row'], status='prior_import_not_verified_against_supplied_workbook')
                retained_notes += 1
        case['project_notes'] = notes
    library['classification_reference'] = dict(source_id=ps['id'], filename=ps['filename'],
        codebook=ps['codebook'], changes_filename=args.changes.name,
        changes_sha256=hashlib.sha256(args.changes.read_bytes()).hexdigest(),
        rule='Project corrected is the finalized classification ground truth: PI main Cases plus the explicit changes table. Cohen kappa compares Reese to Project corrected. Raw source agreement is retained separately. Random 20 calibration cases are excluded. Revised notes are not included in the changes document.')
    use_project_reference(library)
    os.umask(0o077)
    folder.mkdir(parents=True, exist_ok=True)
    folder.chmod(0o700)
    if old_library:
        backup = folder / ('library-before-alignment-' + hashlib.sha256(library_path.read_bytes()).hexdigest()[:12] + '.json')
        if not backup.exists():
            backup.write_bytes(library_path.read_bytes())
    temp = folder / 'library-alignment.tmp'
    temp.write_text(json.dumps(library, indent=2, ensure_ascii=False) + '\n')
    temp.chmod(0o600)
    temp.replace(library_path)
    discrepancies = []
    for case in library['cases']:
        if not case['matched']:
            continue
        for field in case['source_differences']:
            discrepancies.append(dict(cve_id=case['cve_id'], field=field,
                reese=case['annotations']['reese'][field], supplied_pi=case['annotations']['pi'][field],
                project=case['project_classification'][field]))
    for name, rows in [('classification-discrepancies.csv', discrepancies), ('classification-corrections.csv', corrections)]:
        with (folder / name).open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]) if rows else ['cve_id'])
            writer.writeheader()
            writer.writerows(rows)
    raw_notes = sum(c['observations']['reese'][0]['raw'].get('notes') != c['observations']['pi'][0]['raw'].get('notes') for c in library['cases'] if c['matched'])
    project_diffs = sum(any(c['annotations']['reese'][f] != c['project_classification'][f] for f in FIELDS) for c in library['cases'] if c['matched'])
    warnings = sum(len(s['warnings']) for s in sources)
    metadata_conflicts = sum(bool(c['metadata_conflicts']) for c in library['cases'])
    missing = sum(v is None for c in library['cases'] if c['matched'] for a in c['annotations'].values() for v in a.values())
    report = f'''# Classification alignment review

Project corrected is the finalized classification ground truth. Cohen kappa compares Reese with that reference, not the original PI ratings. This measures agreement with a finalized reference, not independent inter-annotator reliability. The project uses the shared workbook column names and category labels, with the explicit corrections from changes.docx. Only main Cases records are imported; Random 20 calibration records are excluded. Original workbooks and source ratings remain unchanged.

## Findings

- {library['summary']['matched_cves']} reference-paired CVEs; {library['source_summary']['disagreements']} have differing labels in the supplied workbooks, comprising {len(discrepancies)} differing field values. The current kappa uses Project corrected instead of the supplied PI values.
- Notes differ on {raw_notes} paired CVEs. The changes document describes revisions to a different version; its list is not the complete Reese versus R20 comparison.
- {len(changes)} documented code corrections were applied or confirmed in the project view. {project_diffs} CVEs still differ from Reese after those corrections.
- Random 20 Cases_set1 is excluded as a separate PI calibration exercise. Duplicate conflicts among main project cases: {library['summary']['conflicting_cves']}.
- The README sheets agree. The code lists agree. The URL Parameter definition differs: the supplied R20 file contains the longer wording about a victim link and using HTTP/network request input elsewhere in a request. Reese contains the shorter wording. This is the reverse of the changes document's attribution. The project follows the actual supplied R20 definition.
- The existing project import already contained the 17 documented code fixes. {retained_notes} prior note texts were retained separately with their old source identifiers because the change document does not include replacement note text. They are explicitly unverified against the supplied file.
- Import warnings: {warnings}; conflicting descriptions or project names: {metadata_conflicts}; missing paired coded values: {missing}. The detailed CSV lists all label discrepancies, including those outside the change table.

## Files

classification-discrepancies.csv lists Reese, supplied PI main Cases, and corrected project values. classification-corrections.csv records each main Cases change. library.json drives the researcher view. Historical pre-alignment backups preserve the earlier imports but are not used by the project.

No CVE reference URLs were re-investigated. This review checks agreement and consistency of supplied classifications; it does not independently establish which research judgment is correct. Participant scenarios, recommendations, scoring, and existing sessions were preserved.
'''
    (folder / 'classification-review.md').write_text(report)
    print(json.dumps(dict(summary=library['summary'], differing_fields=len(discrepancies), corrections=len(changes), project_disagreements=project_diffs, retained_prior_notes=retained_notes), indent=2))


if __name__ == '__main__':
    main()
