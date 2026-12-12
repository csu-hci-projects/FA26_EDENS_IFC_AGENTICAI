import tempfile
import unittest
from collections import Counter
from pathlib import Path
from backend.study import Study, schedule, DIMENSIONS


class StudyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.study = Study(Path(self.temp.name) / 'study.db')

    def tearDown(self):
        self.temp.cleanup()

    def test_counterbalancing(self):
        assignments = Counter()
        seeds = Counter()
        for version in range(4):
            plan = schedule(version)
            self.assertEqual(len(set(i for i, _ in plan)), 12)
            self.assertEqual(Counter(c for _, c in plan), {'text': 6, 'agent': 6})
            self.assertEqual(len(set(c for _, c in plan[:6])), 1)
            for i, condition in plan:
                assignments[i, condition] += 1
                if i in (1, 4, 8):
                    seeds[condition] += 1
        self.assertTrue(all(n == 2 for n in assignments.values()))
        self.assertEqual(seeds, {'text': 6, 'agent': 6})

    def test_complete_session_and_persistence(self):
        for version in range(4):
            state = self.study.create('DEMO-P01', version)
            sid = state['id']
            while state['phase'] != 'complete':
                phase = state['phase']
                if phase in ('trial', 'practice'):
                    self.assertNotIn('ground_truth', state['case'])
                    self.assertNotIn('seeded', state['case'])
                    if state['condition'] == 'text':
                        self.assertNotIn('trail', state['case'])
                        with self.assertRaises(ValueError):
                            self.study.act(sid, 'trail', {'event': 'open'})
                    else:
                        self.study.act(sid, 'trail', {'event': 'open'})
                    with self.assertRaises(ValueError):
                        self.study.export(sid)
                    self.study.act(sid, 'visible', {})
                    state = self.study.act(sid, 'decision', {'decision': state['case']['recommendation']})
                    with self.assertRaises(ValueError):
                        self.study.act(sid, 'decision', {'decision': 'ignore'})
                elif phase == 'confidence':
                    state = self.study.act(sid, 'confidence', {'confidence': 4})
                else:
                    state = self.study.act(sid, 'workload', {'ratings': dict.fromkeys(DIMENSIONS, 50)})
            saved = Study(self.study.database).export(sid)
            trials = [r for r in saved['responses'] if not r['practice']]
            self.assertEqual(len(trials), 12)
            self.assertEqual(sum(r['seeded'] for r in trials), 3)
            self.assertEqual(sum(r['correct'] for r in trials), 9)
            self.assertEqual(sum(r['reliance'] == 'over_reliance' for r in trials), 3)
            self.assertEqual(len(saved['workload']), 2)
            self.assertTrue(all(r['raw_tlx'] == 50 for r in saved['workload']))
            self.assertTrue(all(r['seconds'] >= 0 for r in trials))
            self.assertEqual(saved['summary']['agent']['n'], 6)
            self.assertEqual(saved['summary']['text']['n'], 6)

    def test_validation_and_withdrawal(self):
        s = self.study.create('DEMO', 0)
        with self.assertRaises(ValueError):
            self.study.act(s['id'], 'decision', {'decision': 'update'})
        self.study.act(s['id'], 'withdraw', {})
        self.assertEqual(self.study.export(s['id'])['phase'], 'withdrawn')
        with self.assertRaises(ValueError):
            self.study.act(s['id'], 'visible', {})
        for version in (-1, 4, True, '1'):
            with self.assertRaises(ValueError):
                self.study.create('P01', version)


if __name__ == '__main__':
    unittest.main()
