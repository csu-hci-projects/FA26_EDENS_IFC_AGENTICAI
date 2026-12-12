import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
from backend.annotations import FIELDS, build_library, use_project_reference
from backend.tests.test_annotations import observation
from scripts.align_classifications import apply_changes
from scripts.import_annotations import read_source


class ClassificationAlignmentTests(unittest.TestCase):
    def test_kappa_uses_finalized_reference_and_preserves_raw_comparison(self):
        rows = [observation('reese', value='A'), observation('pi', value='B'),
                observation('reese', cve='CVE-2025-5678', value='B'),
                observation('pi', cve='CVE-2025-5678', value='A')]
        library = build_library([], rows)
        for case in library['cases']:
            case['project_classification'] = dict(case['annotations']['reese'])
        use_project_reference(library)
        self.assertEqual(library['agreement']['language']['kappa'], 1)
        self.assertEqual(library['source_agreement']['language']['kappa'], -1)
        self.assertEqual(library['summary']['disagreements'], 0)
        self.assertEqual(library['source_summary']['disagreements'], 2)
        self.assertTrue(all(c['source_differences'] for c in library['cases']))
        self.assertTrue(all('project_corrected' in row for row in library['agreement']['language']['confusion']))
        use_project_reference(library)
        self.assertEqual(library['source_agreement']['language']['kappa'], -1)

    def test_import_excludes_calibration_sheet_even_when_it_disagrees(self):
        class Sheet:
            def __init__(self, title, rows):
                self.title, self.rows = title, rows

            def iter_rows(self, values_only=True):
                return iter(self.rows)

        class Workbook(list):
            def close(self):
                pass

        headers = ['cve_id', *FIELDS]
        workbook = Workbook([
            Sheet('Codebook', [['code_category', 'code', 'description'],
                               *[[field, 'Unknown', 'Definition'] for field in FIELDS]]),
            Sheet('Cases', [headers, ['CVE-2025-1234', *(['Unknown'] * len(FIELDS))]]),
            Sheet('Random 20 Cases_set1', [headers, ['CVE-2025-1234', *(['Different'] * len(FIELDS))]])])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'source.xlsx'
            path.write_bytes(b'workbook loader mocked')
            with patch('scripts.import_annotations.load_workbook', return_value=workbook):
                source, records = read_source(path, 'pi')
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]['sheet'], 'Cases')
        self.assertEqual(source['excluded_sheets'], ['Random 20 Cases_set1'])
        self.assertEqual(source['warnings'], [])
        self.assertEqual(len(source['codebook']), len(FIELDS))

    def test_corrects_every_occurrence_without_changing_source(self):
        records = [dict(cve_id='CVE-2025-1234', sheet=s, row=3,
                        raw=dict(case_id=1, information_source='Unknown'))
                   for s in ('Cases', 'Random 20 Cases_set1')]
        change = dict(Case='1', CVE='CVE-2025-1234', Field='information_source',
                      old='Unknown', new='URL Parameter')
        result, audit = apply_changes(records, [change], {'information_source': {'URL Parameter'}})
        self.assertEqual([r['raw']['information_source'] for r in records], ['Unknown'] * 2)
        self.assertEqual([r['raw']['information_source'] for r in result], ['URL Parameter'] * 2)
        self.assertEqual(len(audit), 2)
        repeated, audit = apply_changes(result, [change], {'information_source': {'URL Parameter'}})
        self.assertEqual(repeated, result)
        self.assertTrue(all(r['status'] == 'already_applied' for r in audit))

    def test_refuses_unexpected_values_and_case_ids(self):
        record = dict(cve_id='CVE-2025-1234', sheet='Cases', row=3,
                      raw=dict(case_id=2, language='Java'))
        change = dict(Case='1', CVE='CVE-2025-1234', Field='language', old='Unknown', new='PHP')
        with self.assertRaises(ValueError):
            apply_changes([record], [change], {'language': {'PHP'}})
        record['raw']['case_id'] = 1
        with self.assertRaises(ValueError):
            apply_changes([record], [change], {'language': {'PHP'}})
        change['new'] = 'invented'
        with self.assertRaises(ValueError):
            apply_changes([record], [change], {'language': {'PHP'}})
