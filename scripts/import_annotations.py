"""Read source workbooks without editing them; write the local research library JSON.

Run with a Python environment containing openpyxl. The web app itself is dependency-free.
"""
import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backend.annotations import FIELDS, build_library


def load_workbook(path):
    # Only workbook import requires this optional maintenance dependency.
    import openpyxl
    return openpyxl.load_workbook(path, read_only=True, data_only=False)


def read_source(path, annotator):
    path = Path(path).resolve()
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    source = dict(id=f'{annotator}-{digest[:16]}', annotator=annotator, filename=path.name,
                  sha256=digest, sheets=[], codebook=[], warnings=[], excluded_sheets=[])
    records = []
    workbook = load_workbook(path)
    try:
        for sheet in workbook:
            rows = iter(sheet.iter_rows(values_only=True))
            headers = next(rows, ())
            if sheet.title == 'Codebook':
                category = None
                for row in rows:
                    if row[0]:
                        category = row[0]
                    if len(row) > 1 and row[1]:
                        source['codebook'].append(dict(category=category, code=row[1], description=row[2] if len(row) > 2 else None))
                continue
            if 'cve_id' not in headers:
                continue
            # Only the main study cases belong in the project. Other coding
            # exercises (including Random 20) are PI calibration tests.
            if sheet.title != 'Cases':
                source['excluded_sheets'].append(sheet.title)
                continue
            names = [str(h).strip() if h is not None else None for h in headers]
            missing = set(FIELDS) - set(names)
            if missing:
                raise ValueError(f'{path.name}/{sheet.title}: missing headers {sorted(missing)}')
            count = 0
            for number, row in enumerate(rows, 2):
                raw = {key: row[i] if i < len(row) else None for i, key in enumerate(names) if key}
                cve = str(raw.get('cve_id') or '').strip().upper()
                if not re.fullmatch(r'CVE-\d{4}-\d{4,}', cve):
                    # The source has a help-text row directly below the header.
                    if any(v is not None and str(v).strip() for v in raw.values()) and not (number == 2 and str(raw.get('cve_id', '')).startswith('CVE identifier')):
                        source['warnings'].append(f'{sheet.title} row {number}: skipped non-CVE row')
                    continue
                if any(isinstance(v, str) and v.startswith('=') for v in raw.values()):
                    raise ValueError(f'{path.name}/{sheet.title} row {number}: formula found; review instead of importing a stale cached value')
                records.append(dict(cve_id=cve, annotator=annotator, source_id=source['id'], sheet=sheet.title, row=number, raw=raw))
                count += 1
            source['sheets'].append(dict(name=sheet.title, records=count))
    finally:
        workbook.close()
    allowed = {}
    for item in source['codebook']:
        allowed.setdefault(item['category'], set()).add(item['code'])
    for record in records:
        for field in FIELDS:
            value = record['raw'].get(field)
            if value is not None and str(value).strip() and value not in allowed.get(field, set()):
                source['warnings'].append(f"{record['sheet']} row {record['row']}: {field} label outside this workbook's codebook: {value}")
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Source changed during import: {path.name}')
    return source, records


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--reese', nargs='+', required=True, type=Path)
    parser.add_argument('--pi', nargs='+', required=True, type=Path)
    parser.add_argument('--output', type=Path, default=ROOT / 'data/annotations/library.json')
    args = parser.parse_args()
    sources, observations = [], []
    seen = set()
    for who, paths in [('reese', args.reese), ('pi', args.pi)]:
        for path in paths:
            source, records = read_source(path, who)
            if source['id'] in seen:
                raise ValueError(f'Duplicate source input: {path}')
            seen.add(source['id'])
            sources.append(source)
            observations.extend(records)
    result = build_library(sources, observations)
    os.umask(0o077)
    args.output.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    args.output.parent.chmod(0o700)
    temp = args.output.with_suffix('.tmp')
    temp.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    temp.replace(args.output)
    print(json.dumps(result['summary'], indent=2))
    for f, metric in result['agreement'].items():
        print(f, f"n={metric['n']} agreement={metric['observed']:.3f} kappa={metric['kappa']}")
    print('Source warnings:', sum(len(s['warnings']) for s in sources))


if __name__ == '__main__':
    main()
