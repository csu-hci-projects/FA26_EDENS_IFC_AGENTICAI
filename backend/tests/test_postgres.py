"""Real PostgreSQL integration tests; CI provides TEST_DATABASE_URL.

Each test uses a disposable, randomly named schema. Never use production
credentials for these tests.
"""
import os
import unittest
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager

from backend.study import Study, DIMENSIONS


@unittest.skipUnless(os.environ.get('TEST_DATABASE_URL'), 'TEST_DATABASE_URL is not configured')
class PostgresTests(unittest.TestCase):
    def setUp(self):
        import psycopg
        from psycopg import sql
        self.url = os.environ['TEST_DATABASE_URL']
        self.schema = 'test_' + uuid.uuid4().hex
        with psycopg.connect(self.url) as db:
            db.execute(sql.SQL('CREATE SCHEMA {}').format(sql.Identifier(self.schema)))
        schema = self.schema

        class IsolatedStudy(Study):
            @contextmanager
            def connect(inner):
                with psycopg.connect(inner.database) as db:
                    db.execute(sql.SQL('SET LOCAL search_path TO {}').format(sql.Identifier(schema)))
                    yield db

        self.factory = IsolatedStudy
        self.study = self.factory(self.url)

    def tearDown(self):
        import psycopg
        from psycopg import sql
        with psycopg.connect(self.url) as db:
            db.execute(sql.SQL('DROP SCHEMA {} CASCADE').format(sql.Identifier(self.schema)))

    def create(self, condition=None):
        return self.study.create(condition=condition, consent=True,
                                 background=dict(experience='1_to_3', security_course='yes'))

    def test_concurrent_assignments_and_events_are_not_lost(self):
        with ThreadPoolExecutor(max_workers=8) as workers:
            states = list(workers.map(lambda _: self.create(), range(24)))
        self.assertEqual(len({s['id'] for s in states}), 24)
        self.assertEqual(len({s['participant'] for s in states}), 24)
        self.assertTrue(all(c['started'] == 3 for c in self.study.recruitment()['cells']))
        sid = next(s['id'] for s in states if s['condition'] == 'agent')
        with ThreadPoolExecutor(max_workers=8) as workers:
            list(workers.map(lambda _: self.study.act(sid, 'trail', dict(event='open')), range(16)))
        with self.study.connect() as db:
            self.assertEqual(len(self.study.load(sid, db)['events']), 16)

    def test_complete_restart_and_rollback(self):
        state = self.create('text')
        sid = state['id']
        with self.assertRaises(RuntimeError):
            with self.study.connect() as db:
                db.execute('DELETE FROM sessions WHERE id=%s', (sid,))
                raise RuntimeError('Rollback')
        self.assertEqual(self.study.get(sid), state)
        while state['phase'] != 'complete':
            phase = state['phase']
            if phase in ('practice', 'trial'):
                self.study.act(sid, 'visible', {})
                state = self.study.act(sid, 'decision', dict(decision=state['case']['recommendation']))
            elif phase == 'confidence':
                state = self.study.act(sid, 'confidence', dict(confidence=5, reason='Evidence.', evidence=['context'], influence=4))
            elif phase == 'workload':
                state = self.study.act(sid, 'workload', dict(ratings=dict.fromkeys(DIMENSIONS, 50)))
            else:
                state = self.study.act(sid, 'feedback', {})
        restarted = self.factory(self.url)
        self.assertEqual(restarted.get(sid), state)
        self.assertEqual(restarted.export(sid)['summary']['text']['n'], 6)
