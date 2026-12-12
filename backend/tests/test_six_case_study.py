import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from backend.study import DIMENSIONS, SEED_PATTERNS, ROOT, Study


BACKGROUND = dict(experience='1_to_3', security_course='yes')
SURVEY = dict(confidence=5, reason='The deployment evidence supports this action.',
              evidence=['context', 'recommendation'], influence=5)


class SixCaseStudyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.study = Study(Path(self.tmp.name) / 'study.db')

    def tearDown(self):
        self.tmp.cleanup()

    def create(self, condition='text'):
        return self.study.create('SMOKE-TEST', condition=condition, consent=True, background=BACKGROUND)

    def test_consent_is_stored_separately_and_legacy_timestamps_are_migrated(self):
        current = self.create()['id']
        legacy = self.create()['id']
        self.study.act(current, 'withdraw', {})
        self.study.act(legacy, 'withdraw', {})
        with self.study.connect() as db:
            current_state = self.study.load(current, db)
            self.assertNotIn('consent_at', current_state)
            legacy_state = self.study.load(legacy, db)
            legacy_state['consent_at'] = legacy_state['created_at'] - 5
            db.execute('DELETE FROM consent_records WHERE session_id=?', (legacy,))
            db.execute('UPDATE sessions SET state=? WHERE id=?', (json.dumps(legacy_state), legacy))
        with self.assertRaises(ValueError):
            self.study.create('DECLINED', condition='text', consent=False, background=BACKGROUND)

        Study(self.study.database)
        restarted = Study(self.study.database)
        with restarted.connect() as db:
            records = dict(db.execute('SELECT session_id, consent_at FROM consent_records'))
            self.assertEqual(records, {current: current_state['created_at'], legacy: legacy_state['consent_at']})
            self.assertNotIn('consent_at', restarted.load(legacy, db))
        for sid in (current, legacy):
            self.assertNotIn('consent_at', restarted.export(sid))
        with restarted.connect() as db:
            db.execute('DELETE FROM sessions WHERE id=?', (legacy,))
            self.assertIsNone(db.execute('SELECT 1 FROM consent_records WHERE session_id=?', (legacy,)).fetchone())

    def test_shared_pool_and_version_table_are_reproducible_and_balanced(self):
        pools = self.study.case_pools
        self.assertEqual(pools['text'], pools['agent'])
        self.assertEqual(set(pools['text']), {c['id'] for c in self.study.cases['trials']})
        restarted = Study(self.study.database)
        self.assertEqual(pools, restarted.case_pools)
        self.assertEqual(self.study.version_cases, restarted.version_cases)
        cases = self.study.version_cases
        self.assertEqual(cases[0], cases[2])
        self.assertEqual(cases[1], cases[3])
        self.assertFalse(set(cases[0]) & set(cases[1]))
        self.assertEqual(SEED_PATTERNS, [[3, 4, 5], [3, 4, 5], [0, 1, 2], [0, 1, 2]])
        counts = Counter((cid, i in SEED_PATTERNS[v])
                         for v, subset in enumerate(cases) for i, cid in enumerate(subset))
        self.assertEqual(counts, {(cid, seeded): 1 for cid in pools['text'] for seeded in (False, True)})

    def test_all_eight_condition_versions_complete_and_freeze(self):
        for condition in ('text', 'agent'):
            versions = set()
            for _ in range(4):
                state = self.create(condition)
                versions.add(state['version'])
                sid = state['id']
                with self.study.connect() as db:
                    initial_plan = self.study.load(sid, db)['trial_plan']
                seen = []
                while state['phase'] != 'complete':
                    phase = state['phase']
                    self.assertNotIn('trial_plan', state)
                    self.assertNotIn('seed_patterns', state)
                    if phase in ('practice', 'trial'):
                        self.assertEqual(state['condition'], condition)
                        self.assertEqual('trail' in state['case'], condition == 'agent')
                        self.assertNotIn('ground_truth', state['case'])
                        if phase == 'trial':
                            seen.append(state['case']['id'])
                        displayed = state['case']
                        self.study.act(sid, 'visible', {})
                        state = self.study.act(sid, 'decision', dict(decision=state['case']['recommendation']))
                        self.assertEqual(state['case'], displayed)
                        self.assertIsNone(state['started_at'])
                    elif phase == 'confidence':
                        self.assertNotIn('ground_truth', state['case'])
                        self.assertNotIn('seeded', state['case'])
                        self.assertIn(state['submitted_decision'], ('update', 'ignore', 'investigate'))
                        for hidden in ('ground_truth', 'seeded', 'correct', 'recommendation'):
                            self.assertNotIn(hidden, state)
                        with self.assertRaises(ValueError):
                            self.study.act(sid, 'decision', dict(decision='ignore'))
                        self.assertEqual(self.study.get(sid)['submitted_decision'], state['submitted_decision'])
                        state = self.study.act(sid, 'confidence', SURVEY)
                    elif phase == 'workload':
                        state = self.study.act(sid, 'workload', dict(ratings=dict.fromkeys(DIMENSIONS, 50)))
                        self.assertEqual(state['phase'], 'feedback')
                    else:
                        state = self.study.act(sid, 'feedback', dict(feedback='Useful evidence.'))
                exported = Study(self.study.database).export(sid)
                rows = [r for r in exported['responses'] if not r['practice']]
                self.assertEqual(set(seen), set(self.study.version_cases[state['version']]))
                expected = dict(zip(self.study.version_cases[state['version']],
                                    [i in SEED_PATTERNS[state['version']] for i in range(6)]))
                self.assertEqual({r['case_id']: r['seeded'] for r in rows}, expected)
                self.assertEqual(len(rows), 6)
                self.assertEqual(sum(r['seeded'] for r in rows), 3)
                self.assertEqual(sum(r['correct'] for r in rows), 3)
                self.assertEqual(len(exported['workload']), 1)
                self.assertEqual(exported['trial_plan'], initial_plan)
                self.assertTrue(all('questionnaire_seconds' in r for r in rows))
                for row in rows:
                    self.assertEqual((row['confidence'], row['influence'], row['rating_scale_max']), (5, 5, 5))
                self.assertEqual(state, Study(self.study.database).get(sid))
                self.assertNotIn('timing', state)
                self.assertEqual(exported['timing']['completed'], 6)
                self.assertEqual(exported['summary'][condition]['n'], 6)
                self.assertEqual(exported['summary']['agent' if condition == 'text' else 'text']['n'], 0)
            self.assertEqual(versions, set(range(4)))

    def test_prior_six_case_release_resumes_frozen_plan(self):
        state = self.create('agent')
        sid = state['id']
        # Represent a persisted v1 release with a different six-case pool.
        with self.study.connect() as db:
            saved = self.study.load(sid, db)
            saved['protocol'] = 'six-case-between-subjects-v1'
            saved['design_hash'] = 'prior-disjoint-release'
            prior = list(reversed(self.study.case_pools['agent']))[:6]
            saved['trial_plan'] = [dict(case_id=cid, condition='agent', seeded=i < 3)
                                   for i, cid in enumerate(prior)]
            saved['materials']['trials'] = [c for c in self.study.cases['trials'] if c['id'] in prior]
            saved.pop('version_cases')
            db.execute('UPDATE sessions SET state=? WHERE id=?', (json.dumps(saved), sid))
        restarted = Study(self.study.database)
        restarted.act(sid, 'visible', {})
        restarted.act(sid, 'decision', dict(decision='update'))
        current = restarted.act(sid, 'confidence', SURVEY)
        self.assertEqual(current['protocol'], 'six-case-between-subjects-v1')
        self.assertEqual(current['case']['id'], prior[0])
        with restarted.connect() as db:
            self.assertEqual(restarted.load(sid, db)['trial_plan'], saved['trial_plan'])
        self.assertNotEqual(restarted.config()['design_hash'], saved['design_hash'])

    def test_review_trail_events_do_not_change_timing_or_original_inspection(self):
        for condition in ('text', 'agent'):
            state = self.create(condition)
            sid = state['id']
            self.study.act(sid, 'visible', {})
            state = self.study.act(sid, 'decision', dict(decision='update'))
            timing = state['timing']
            if condition == 'agent':
                self.study.act(sid, 'trail', dict(event='open'))
                with self.study.connect() as db:
                    saved = self.study.load(sid, db)
                self.assertFalse(saved['responses'][-1]['trail_opened'])
                self.assertEqual(saved['events'][-1]['phase'], 'confidence')
                self.assertIsNone(saved['started'])
            else:
                with self.assertRaises(ValueError):
                    self.study.act(sid, 'trail', dict(event='open'))
            self.assertEqual(self.study.get(sid)['timing'], timing)
            with self.assertRaises(ValueError):
                self.study.act(sid, 'visible', {})

    def test_questionnaire_time_excluded_and_visible_idempotent(self):
        sid = self.create()['id']
        for at, action, payload in [(100, 'visible', {}), (104, 'visible', {}),
                                    (110, 'decision', dict(decision='update')),
                                    (200, 'confidence', SURVEY), (300, 'visible', {}),
                                    (307, 'decision', dict(decision='ignore')),
                                    (500, 'confidence', SURVEY), (600, 'visible', {}),
                                    (605, 'decision', dict(decision='update'))]:
            with patch('backend.study.time.time', return_value=at):
                state = self.study.act(sid, action, payload)
        self.assertEqual(state['timing']['total_seconds'], 12)
        self.assertEqual(state['case_seconds'], 5)
        self.assertEqual(state['timing']['average_seconds'], 6)
        with self.study.connect() as db:
            rows = self.study.load(sid, db)['responses']
        self.assertEqual(rows[0]['seconds'], 10)
        self.assertEqual(rows[0]['questionnaire_seconds'], 90)
        self.assertEqual(rows[1]['questionnaire_seconds'], 193)

    @unittest.skipUnless((ROOT / 'data/private/selected_cases.json').exists(), 'Private materials unavailable')
    def test_real_materials_all_eight_versions(self):
        self.study = Study(self.study.database, ROOT / 'data/private/selected_cases.json')
        self.test_all_eight_condition_versions_complete_and_freeze()

    def test_invalid_survey_and_consent_rejected_without_advancing(self):
        with self.assertRaises(ValueError):
            self.study.create('P01', condition='text', background=BACKGROUND, consent=False)
        state = self.create()
        sid = state['id']
        self.study.act(sid, 'visible', {})
        state = self.study.act(sid, 'decision', dict(decision='update'))
        self.assertEqual(state['rating_scale_max'], 5)
        for payload in [dict(confidence=4), dict(SURVEY, evidence=['trail']),
                        dict(SURVEY, reason=' '), dict(SURVEY, confidence=6),
                        dict(SURVEY, influence=6), dict(SURVEY, confidence=0),
                        dict(SURVEY, influence=0)]:
            with self.assertRaises(ValueError):
                self.study.act(sid, 'confidence', payload)
            self.assertEqual(self.study.get(sid)['phase'], 'confidence')
        self.study.act(sid, 'withdraw', {})
        self.assertEqual(self.study.export(sid)['phase'], 'withdrawn')


if __name__ == '__main__':
    unittest.main()
