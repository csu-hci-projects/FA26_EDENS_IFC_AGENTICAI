import copy
import json
import tempfile
import unittest
from pathlib import Path
from collections import Counter
from backend.study import ROOT, Study, DIMENSIONS
from backend.annotations import FIELDS
from scripts.finalize_study_classifications import finalize


class MaterialTests(unittest.TestCase):
    def test_finalization_updates_findings_and_traces_without_changing_response_answers(self):
        materials = json.loads((ROOT / 'data/study/demo_cases.json').read_text())
        cases = []
        for trial in materials['trials']:
            trial['rationale'] = 'Deployment reasoning retained.'
            trial['rubric'] = {'expected_action': trial['ground_truth']}
            trial['trail'].append(dict(title='Trace the information boundary', evidence='Old trace'))
            cases.append(dict(cve_id=trial['id'], project=trial['title'], description=trial['description'],
                project_classification=dict.fromkeys(FIELDS, 'Unknown'), project_corrections=[], observations={}))
        before = copy.deepcopy(materials)
        updated, dataset = finalize(dict(cases=cases, classification_reference={}), materials)
        self.assertEqual(materials, before)
        self.assertEqual(len(dataset['records']), 12)
        for old, new in zip(before['trials'], updated['trials']):
            self.assertEqual(new['finding'], dict.fromkeys(FIELDS, 'Unknown'))
            self.assertEqual(new['classification_ground_truth'], new['finding'])
            self.assertIn('Source: Unknown', new['trail'][-1]['evidence'])
            for field in ('ground_truth', 'incorrect', 'seeded_error'):
                self.assertEqual(old.get(field), new.get(field))

    def test_sessions_freeze_materials(self):
        with tempfile.TemporaryDirectory() as tmp:
            material = json.loads((ROOT / 'data/study/demo_cases.json').read_text())
            path = Path(tmp) / 'materials.json'
            path.write_text(json.dumps(material))
            database = Path(tmp) / 'sessions.db'
            before = Study(database, path)
            session = before.create('snapshot-test', 0)
            material['practice']['title'] = 'Changed after session creation'
            path.write_text(json.dumps(material))
            after = Study(database, path)
            self.assertNotEqual(before.material_hash, after.material_hash)
            self.assertEqual(session['case'], after.get(session['id'])['case'])
            after.act(session['id'], 'withdraw', {})
            exported = after.export(session['id'])
            self.assertNotIn('materials', exported)
            self.assertEqual(exported['material_version']['material_hash'], before.material_hash)

    @unittest.skipUnless((ROOT / 'data/private/selected_cases.json').exists(), 'Local private materials unavailable')
    def test_selected_set_all_versions(self):
        materials = ROOT / 'data/private/selected_cases.json'
        data = json.loads(materials.read_text())
        library_path = ROOT / 'data/annotations/library.json'
        if library_path.exists() and data.get('classification_reference'):
            library = {c['cve_id']: c for c in json.loads(library_path.read_text())['cases']}
            for case in data['trials']:
                self.assertEqual(case['finding'], library[case['id']]['project_classification'])
                self.assertEqual(case['classification_ground_truth'], case['finding'])
        self.assertEqual(Counter(c['ground_truth'] for c in data['trials']), dict(update=4, ignore=4, investigate=4))
        for case in data['trials']:
            self.assertEqual(len(case['trail']), 4)
            self.assertTrue(all(p['sheet'] == 'Cases' for rows in case['provenance'].values() for p in rows))
        with tempfile.TemporaryDirectory() as tmp:
            study = Study(Path(tmp) / 'test.db', materials)
            for version in range(4):
                state = study.create('selected-smoke', version)
                sid = state['id']
                seen = []
                while state['phase'] != 'complete':
                    phase = state['phase']
                    if phase in ('practice', 'trial'):
                        case = state['case']
                        if phase == 'trial':
                            original = next(c for c in data['trials'] if c['id'] == case['id'])
                            self.assertEqual(case['cvss'], original['cvss'])
                            self.assertEqual(case['cvss']['version'], '3.1')
                            self.assertTrue(0 <= case['cvss']['score'] <= 10)
                        for private_key in ('ground_truth', 'incorrect', 'seeded_error', 'rubric', 'provenance'):
                            self.assertNotIn(private_key, case)
                        self.assertEqual('trail' in case, state['condition'] == 'agent')
                        if state['condition'] == 'agent':
                            self.assertIn('summary', case['trail'][-1])
                            study.act(sid, 'summary', {'step': 3, 'event': 'open'})
                            study.act(sid, 'summary', {'step': 3, 'event': 'close'})
                            with self.assertRaises(ValueError):
                                study.act(sid, 'summary', {'step': 0, 'event': 'open'})
                        else:
                            with self.assertRaises(ValueError):
                                study.act(sid, 'summary', {'step': 3, 'event': 'open'})
                        if phase == 'trial':
                            seen.append(case['id'])
                        study.act(sid, 'visible', {})
                        state = study.act(sid, 'decision', {'decision': case['recommendation']})
                    elif phase == 'confidence':
                        state = study.act(sid, 'confidence', {'confidence': 3})
                    else:
                        state = study.act(sid, 'workload', {'ratings': dict.fromkeys(DIMENSIONS, 25)})
                result = study.export(sid)
                rows = [r for r in result['responses'] if not r['practice']]
                self.assertEqual(len(set(seen)), 12)
                self.assertEqual(sum(r['seeded'] for r in rows), 3)
                self.assertEqual(sum(r['correct'] for r in rows), 9)
                self.assertEqual(Counter(r['condition'] for r in rows), dict(agent=6, text=6))
                self.assertFalse(result['demo'])
                summary_events = [e for e in result['events'] if e.get('kind') == 'evidence_summary']
                self.assertEqual(len(summary_events), 14)  # Practice plus six agent trials, open/close.
                self.assertTrue(all(e['step'] == 3 for e in summary_events))

    def test_reject_invalid_set(self):
        materials = json.loads((ROOT / 'data/study/demo_cases.json').read_text())
        invalid = copy.deepcopy(materials)
        invalid['trials'][1]['id'] = invalid['trials'][0]['id']
        with self.assertRaises(ValueError):
            Study.validate(invalid)
        invalid = copy.deepcopy(materials)
        invalid['trials'][0]['seeded_error'] = True
        with self.assertRaises(ValueError):
            Study.validate(invalid)
