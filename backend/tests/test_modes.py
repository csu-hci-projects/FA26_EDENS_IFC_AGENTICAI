"""Mode separation and the complete 24-participant allocation rehearsal."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from backend.study import DIMENSIONS, Study


class PrototypeModeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.study = Study(Path(self.tmp.name) / 'study.db')

    def finish(self, state):
        sid = state['id']
        while state['phase'] != 'complete':
            phase = state['phase']
            if phase in ('practice', 'trial'):
                self.study.act(sid, 'visible', {})
                state = self.study.act(sid, 'decision', dict(decision=state['case']['recommendation']))
            elif phase == 'confidence':
                state = self.study.act(sid, 'confidence', dict(confidence=5,
                    reason='Evidence', evidence=['context'], influence=4))
            elif phase == 'workload':
                state = self.study.act(sid, 'workload', dict(ratings=dict.fromkeys(DIMENSIONS, 50)))
            else:
                state = self.study.act(sid, 'feedback', dict(feedback=''))
        return state

    def test_assignment_counts_only_included_completions_in_same_scope(self):
        kwargs = dict(condition='text', consent=True,
                      background=dict(experience='1_to_3', security_course='yes'))
        with patch('backend.study.secrets.choice', side_effect=lambda choices: choices[0]) as choose:
            first = self.study.create('first', **kwargs)
            self.study.create('active', **kwargs)
            choose.assert_called_with([0, 1, 2, 3])
            self.study.act(first['id'], 'withdraw', {})
            completing = self.study.create('completing', **kwargs)
            choose.assert_called_with([0, 1, 2, 3])
            self.finish(completing)
            self.study = Study(self.study.database)
            self.study.create('after-completion', **kwargs)
            choose.assert_called_with([1, 2, 3])

            self.study.create('other-condition', **dict(kwargs, condition='agent'))
            choose.assert_called_with([0, 1, 2, 3])
            Study(self.study.database, deployment_mode='demo').create('other-deployment', **kwargs)
            choose.assert_called_with([0, 1, 2, 3])
            self.study.update_recruitment([completing['id']], True)
            self.study.create('after-exclusion', **kwargs)
            choose.assert_called_with([0, 1, 2, 3])
            self.study.update_recruitment([completing['id']], False)
            self.study.create('after-restoring', **kwargs)
            choose.assert_called_with([1, 2, 3])
            with self.study.connect() as db:
                saved = self.study.load(completing['id'], db)
                saved['design_hash'] = 'previous-release'
                db.execute('UPDATE sessions SET state=? WHERE id=?', (json.dumps(saved), completing['id']))
            self.study.create('new-release', **kwargs)
            choose.assert_called_with([0, 1, 2, 3])

    def test_demo_exploration_never_records_or_changes_allocation(self):
        before = self.study.recruitment()
        for _ in range(2):
            demo = self.study.demo()
            self.assertEqual(len(demo['cases']), 12)
            for case in demo['cases']:
                self.assertIn('trail', case)
                for hidden in ('ground_truth', 'incorrect', 'seeded', 'seeded_error'):
                    self.assertNotIn(hidden, case)
        self.assertEqual(self.study.recruitment(), before)
        with self.study.connect() as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM sessions').fetchone()[0], 0)

    def test_24_completed_subjects_three_per_version_per_condition(self):
        for condition in ('text', 'agent'):
            for participant in range(12):
                state = self.study.create(f'{condition}-{participant}', condition=condition,
                    consent=True, background=dict(experience='1_to_3', security_course='yes'))
                sid = state['id']
                while state['phase'] != 'complete':
                    phase = state['phase']
                    if phase in ('practice', 'trial'):
                        self.assertEqual(state['condition'], condition)
                        self.assertEqual('trail' in state['case'], condition == 'agent')
                        self.study.act(sid, 'visible', {})
                        state = self.study.act(sid, 'decision', dict(decision=state['case']['recommendation']))
                    elif phase == 'confidence':
                        state = self.study.act(sid, 'confidence', dict(confidence=5,
                            reason='Evidence', evidence=['context'], influence=4))
                    elif phase == 'workload':
                        state = self.study.act(sid, 'workload', dict(ratings=dict.fromkeys(DIMENSIONS, 50)))
                    else:
                        state = self.study.act(sid, 'feedback', dict(feedback=''))
                log = self.study.export(sid)
                trials = [r for r in log['responses'] if not r['practice']]
                self.assertEqual(len(trials), 6)
                self.assertEqual(sum(r['seeded'] for r in trials), 3)
                self.assertEqual([r['case_id'] for r in trials], [t['case_id'] for t in log['trial_plan']])
        counts = self.study.recruitment()
        self.assertEqual(counts['target'], 24)
        self.assertEqual(len(counts['cells']), 8)
        for cell in counts['cells']:
            self.assertEqual(cell['complete'], 3)
            self.assertEqual(cell['started'], 3)
            self.assertEqual(cell['active'], 0)
        last_log = self.study.export(sid)
        updated = self.study.update_recruitment([sid], True)
        self.assertEqual(sum(c['complete'] for c in updated['cells']), 23)
        self.assertEqual(updated['excluded'], 1)
        excluded_log = self.study.export(sid)
        self.assertEqual(excluded_log['responses'], last_log['responses'])
        self.assertEqual(excluded_log['trial_plan'], last_log['trial_plan'])
        self.assertTrue(excluded_log['recruitment_excluded'])
        restored = self.study.update_recruitment([sid], False)
        self.assertTrue(all(c['complete'] == 3 for c in restored['cells']))

    def test_exclusions_reset_counts_and_assignment_without_deleting_sessions(self):
        kwargs = dict(condition='text', consent=True,
                      background=dict(experience='1_to_3', security_course='yes'))
        states = [self.study.create(f'test-{i}', **kwargs) for i in range(4)]
        first = states[0]
        updated = self.study.update_recruitment([first['id']], True)
        self.assertEqual(updated['excluded'], 1)
        self.assertEqual(sum(c['started'] for c in updated['cells']), 3)
        with patch('backend.study.secrets.choice', side_effect=lambda choices: choices[0]) as choose:
            self.study.create('real-participant', **kwargs)
            choose.assert_called_with([0, 1, 2, 3])
        # Exclusion survives resumed activity and server restarts.
        self.study.act(first['id'], 'withdraw', {})
        self.study = Study(self.study.database)
        self.assertEqual(sum(c['withdrawn'] for c in self.study.recruitment()['cells']), 0)
        self.assertTrue(self.study.export(first['id'])['recruitment_excluded'])
        ids = [s['id'] for s in self.study.recruitment()['sessions']]
        reset = self.study.update_recruitment(ids, True)
        self.assertEqual(sum(c['started'] for c in reset['cells']), 0)
        self.assertEqual(len(reset['sessions']), 5)
        with self.study.connect() as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM sessions').fetchone()[0], 5)
        self.study.update_recruitment([first['id']], False)
        self.assertEqual(sum(c['withdrawn'] for c in self.study.recruitment()['cells']), 1)
        self.assertEqual(len(self.study.export(first['id'])['recruitment_history']), 2)

    def test_invalid_or_out_of_scope_exclusions_roll_back_entire_batch(self):
        kwargs = dict(condition='text', consent=True,
                      background=dict(experience='1_to_3', security_course='yes'))
        state = self.study.create('current', **kwargs)
        for ids, excluded in [(None, True), ([], True), ([state['id']], 'true'),
                              ([{}], True), ([state['id']] * 201, True)]:
            with self.assertRaises(ValueError):
                self.study.update_recruitment(ids, excluded)
        other = Study(self.study.database, deployment_mode='demo').create('other', **kwargs)
        for sid in ('missing', other['id']):
            with self.assertRaises((KeyError, ValueError)):
                self.study.update_recruitment([state['id'], sid], True)
            self.assertEqual(self.study.recruitment()['excluded'], 0)

    def test_counts_separate_withdrawals_active_release_and_deployment(self):
        kwargs = dict(condition='text', consent=True,
                      background=dict(experience='1_to_3', security_course='yes'))
        first = self.study.create('withdrawn', **kwargs)
        self.study.act(first['id'], 'withdraw', {})
        active = self.study.create('active', **kwargs)
        self.assertEqual(sum(c['withdrawn'] for c in self.study.recruitment()['cells']), 1)
        self.assertEqual(sum(c['active'] for c in self.study.recruitment()['cells']), 1)
        other = Study(self.study.database, deployment_mode='demo')
        self.assertEqual(sum(c['started'] for c in other.recruitment()['cells']), 0)
        # Incomplete sessions do not affect version assignment in either deployment.
        with patch('backend.study.secrets.choice', side_effect=lambda choices: choices[0]) as choose:
            for _ in range(4):
                other.create('rehearsal', **kwargs)
                choose.assert_called_with([0, 1, 2, 3])
        self.assertEqual([c['started'] for c in other.recruitment()['cells'][:4]], [4, 0, 0, 0])
        with self.study.connect() as db:
            saved = self.study.load(active['id'], db)
            saved['design_hash'] = 'previous-release'
            db.execute('UPDATE sessions SET state=? WHERE id=?', (json.dumps(saved), active['id']))
        self.assertEqual(sum(c['started'] for c in self.study.recruitment()['cells']), 1)
