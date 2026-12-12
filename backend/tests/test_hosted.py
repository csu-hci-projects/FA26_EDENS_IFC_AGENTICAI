import io
import json
import tempfile
import unittest
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from backend.hosted import create_app, from_environment
from backend.study import Study, DIMENSIONS, SESSION_IDLE_SECONDS

ORIGIN = 'https://ifc-demo.reeseedens.dev'
KEY = 'test-research-key-' + 'x' * 32


class HostedTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.study = Study(Path(self.tmp.name) / 'results.db', deployment_mode='demo')
        self.app = create_app(self.study, [ORIGIN], KEY)

    def tearDown(self):
        self.tmp.cleanup()

    def request(self, path, method='GET', payload=None, **overrides):
        body = json.dumps(payload).encode() if payload is not None else b''
        env = dict(PATH_INFO=path, REQUEST_METHOD=method, HTTP_ORIGIN=ORIGIN,
                   CONTENT_TYPE='application/json', CONTENT_LENGTH=str(len(body)))
        env['wsgi.input'] = io.BytesIO(body)
        env.update(overrides)
        response = {}
        def start(status, headers):
            response.update(status=int(status.split()[0]), headers=dict(headers))
        data = b''.join(self.app(env, start))
        response['data'] = json.loads(data) if response['headers']['Content-Type'] == 'application/json' else data
        return response

    def test_concurrent_starts_respect_targets_and_assign_distinct_codes(self):
        payload = dict(consent=True,
                       background=dict(experience='1_to_3', security_course='yes'))
        requests = [dict(payload, condition='text', participant='CLIENT-SUPPLIED')] * 28
        with ThreadPoolExecutor(max_workers=6) as workers:
            results = list(workers.map(
                lambda data: self.request('/api/sessions', 'POST', data), requests))
        self.assertEqual(Counter(r['status'] for r in results), {200: 24, 409: 4})
        self.assertTrue(all('currently taken' in r['data']['error']
                            for r in results if r['status'] == 409))
        codes = set()
        states = [r['data'] for r in results if r['status'] == 200]
        for state in states:
            self.assertRegex(state['participant'], r'^P-[0-9A-F]{12}$')
            self.assertEqual(self.study.get(state['id'])['participant'], state['participant'])
            codes.add(state['participant'])
        self.assertEqual(len(codes), 24)
        self.assertEqual(Counter((s['condition'], s['version']) for s in states),
                         {(condition, version): 3 for condition in ('text', 'agent') for version in range(4)})

        withdrawn = states[0]
        self.request(f'/api/sessions/{withdrawn["id"]}/withdraw', 'POST', {})
        replacement = self.request('/api/sessions', 'POST', payload)
        self.assertEqual(replacement['status'], 200)
        self.assertEqual((replacement['data']['condition'], replacement['data']['version']),
                         (withdrawn['condition'], withdrawn['version']))

    def test_t2_catches_up_once_then_random_assignment_survives_restart(self):
        payload = dict(consent=True, background=dict(experience='1_to_3', security_course='yes'))
        for i in range(3):
            self.study.create(f'existing-{i}', condition='text', **payload)
        with patch('backend.study.secrets.choice', side_effect=lambda choices: choices[-1]) as choose:
            for expected_version in (3, 2, 1):
                state = self.request('/api/sessions', 'POST', payload)['data']
                self.assertEqual(state['condition'], 'agent')
                self.assertEqual(state['version'], expected_version)
                with self.study.connect() as db:
                    self.assertEqual(self.study.load(state['id'], db)['assignment_method'], 't2_catchup')
                self.assertTrue(all(isinstance(call.args[0][0], int) for call in choose.call_args_list))
                choose.reset_mock()
                self.study = Study(self.study.database, deployment_mode='demo')
                self.app = create_app(self.study, [ORIGIN], KEY)
            # Equality restores a random choice between both groups. Choosing T1
            # repeatedly afterward must not restart catch-up, even after restart.
        with patch('backend.study.secrets.choice', side_effect=lambda choices: choices[0]) as choose:
            for _ in range(2):
                state = self.request('/api/sessions', 'POST', payload)['data']
                self.assertEqual(state['condition'], 'text')
                self.assertEqual(choose.call_args_list[-2].args[0], ['text', 'agent'])
                with self.study.connect() as db:
                    self.assertEqual(self.study.load(state['id'], db)['assignment_method'], 'random_available_condition')
                self.study = Study(self.study.database, deployment_mode='demo')
                self.app = create_app(self.study, [ORIGIN], KEY)

    def test_t2_catchup_counts_only_included_current_occupied_sessions(self):
        payload = dict(consent=True, background=dict(experience='1_to_3', security_course='yes'))
        self.study.create('included', condition='text', **payload)
        excluded = self.study.create('excluded', condition='text', **payload)
        self.study.update_recruitment([excluded['id']], True)
        withdrawn = self.study.create('withdrawn', condition='text', **payload)
        self.study.act(withdrawn['id'], 'withdraw', {})
        Study(self.study.database, deployment_mode='local').create('other-mode', condition='text', **payload)
        first = self.request('/api/sessions', 'POST', payload)['data']
        self.assertEqual(first['condition'], 'agent')
        with patch('backend.study.secrets.choice', side_effect=lambda choices: choices[0]) as choose:
            self.request('/api/sessions', 'POST', payload)
            self.assertEqual(choose.call_args_list[0].args[0], ['text', 'agent'])

    def test_idle_spots_reopen_and_expired_sessions_cannot_continue(self):
        payload = dict(consent=True, background=dict(experience='1_to_3', security_course='yes'))
        with patch('backend.study.PARTICIPANTS_PER_VERSION', 1), patch('backend.study.time.time') as now:
            now.return_value = 100
            states = [self.request('/api/sessions', 'POST', payload)['data'] for _ in range(8)]
            expiring = states[0]
            now.return_value = 200
            for state in states[1:]:
                self.request(f'/api/sessions/{state["id"]}/visible', 'POST', {})
            now.return_value = 100 + SESSION_IDLE_SECONDS
            replacement = self.request('/api/sessions', 'POST', payload)
            self.assertEqual(replacement['status'], 200)
            self.assertEqual((replacement['data']['condition'], replacement['data']['version']),
                             (expiring['condition'], expiring['version']))
            stopped = self.request(f'/api/sessions/{expiring["id"]}/visible', 'POST', {})['data']
            self.assertEqual(stopped['phase'], 'withdrawn')
            self.assertTrue(stopped['expired'])
            self.assertEqual(self.request('/api/sessions', 'POST', payload)['status'], 409)

    @patch('backend.study.PARTICIPANTS_PER_VERSION', 1)
    def test_completed_slots_close_recruitment_and_exports_require_key(self):
        payload = dict(consent=True, background=dict(experience='1_to_3', security_course='yes'))
        for _ in range(8):
            result = self.request('/api/sessions', 'POST', payload)
            self.assertEqual(result['status'], 200)
            state = result['data']
            sid = state['id']
            condition = state['condition']
            while state['phase'] != 'complete':
                self.assertNotIn('ground_truth', state)
                if 'case' in state:
                    self.assertNotIn('ground_truth', state['case'])
                    self.assertEqual('trail' in state['case'], condition == 'agent')
                phase = state['phase']
                if phase in ('practice', 'trial'):
                    self.request(f'/api/sessions/{sid}/visible', 'POST', {})
                    action, data = 'decision', dict(decision=state['case']['recommendation'])
                elif phase == 'confidence':
                    action, data = 'confidence', dict(confidence=5, reason='Evidence supports action.', evidence=['context'], influence=4)
                elif phase == 'workload':
                    action, data = 'workload', dict(ratings=dict.fromkeys(DIMENSIONS, 50))
                else:
                    action, data = 'feedback', dict(feedback='Demo complete.')
                result = self.request(f'/api/sessions/{sid}/{action}', 'POST', data)
                self.assertEqual(result['status'], 200)
                state = result['data']
            for hidden in ('responses', 'summary', 'timing', 'case_seconds', 'started_at',
                           'case', 'submitted_decision', 'trial_plan', 'workload', 'feedback'):
                self.assertNotIn(hidden, state)
            self.assertEqual(self.request(f'/api/sessions/{sid}')['data'], state)
            export_path = f'/api/sessions/{sid}/export'
            self.assertEqual(self.request(export_path)['status'], 401)
            self.assertEqual(self.request(export_path, HTTP_AUTHORIZATION='Bearer wrong')['status'], 401)
            exported = self.request(export_path, HTTP_AUTHORIZATION='Bearer ' + KEY)
            self.assertEqual(exported['status'], 200)
            self.assertEqual(exported['data']['summary'][condition]['n'], 6)
            self.assertNotIn('materials', exported['data'])
            self.assertEqual(exported['data']['deployment_mode'], 'demo')
            self.assertEqual(exported['data']['assignment_method'], 'random_available_condition')
        result = self.request('/api/sessions', 'POST', payload)
        self.assertEqual(result['status'], 409)
        self.assertIn('reached its completion target', result['data']['error'])

    def test_withdrawn_session_is_private_after_refresh_and_restart(self):
        state = self.study.create('PRIVATE', condition='agent', consent=True,
            background=dict(experience='1_to_3', security_course='yes'))
        sid = state['id']
        self.request(f'/api/sessions/{sid}/visible', 'POST', {})
        self.request(f'/api/sessions/{sid}/decision', 'POST', dict(decision='ignore'))
        stopped = self.request(f'/api/sessions/{sid}/withdraw', 'POST', {})
        self.assertEqual(stopped['status'], 200)
        self.assertEqual(stopped['data']['phase'], 'withdrawn')
        for hidden in ('responses', 'summary', 'timing', 'case_seconds', 'started_at',
                       'case', 'submitted_decision', 'trial_plan', 'workload', 'feedback'):
            self.assertNotIn(hidden, stopped['data'])
        self.app = create_app(Study(self.study.database, deployment_mode='demo'), [ORIGIN], KEY)
        self.assertEqual(self.request(f'/api/sessions/{sid}')['data'], stopped['data'])
        for key in ('', 'Bearer wrong', 'Bearer ' + sid):
            self.assertEqual(self.request(f'/api/sessions/{sid}/export',
                HTTP_AUTHORIZATION=key)['status'], 401)
        exported = self.request(f'/api/sessions/{sid}/export', HTTP_AUTHORIZATION='Bearer ' + KEY)
        self.assertEqual(exported['status'], 200)
        self.assertEqual(len(exported['data']['responses']), 1)
        self.assertIn('timing', exported['data'])

    def test_origin_content_size_and_private_routes(self):
        for origin in ('https://evil.example', '', 'null', ORIGIN + '.evil.example'):
            self.assertEqual(self.request('/api/sessions', 'POST', {}, HTTP_ORIGIN=origin)['status'], 403)
        self.assertEqual(self.request('/api/sessions', 'POST', {}, CONTENT_TYPE='text/plain')['status'], 415)
        self.assertEqual(self.request('/api/sessions', 'POST', {}, CONTENT_LENGTH='20000')['status'], 413)
        self.assertEqual(self.request('/api/sessions', 'POST', ['invalid'])['status'], 400)
        self.assertEqual(self.request('/', 'DELETE')['status'], 405)
        for path in ('/api/research', '/research', '/data/private/selected_cases.json', '/../../README.md'):
            self.assertEqual(self.request(path)['status'], 404)

    def test_demo_does_not_create_sessions_and_counts_require_research_key(self):
        for _ in range(2):
            response = self.request('/api/demo')
            self.assertEqual(response['status'], 200)
            self.assertEqual(len(response['data']['cases']), 12)
            self.assertNotIn('ground_truth', json.dumps(response['data']))
        self.assertEqual(self.request('/api/recruitment')['status'], 401)
        self.assertEqual(self.request('/api/recruitment', HTTP_AUTHORIZATION='Bearer wrong')['status'], 401)
        counts = self.request('/api/recruitment', HTTP_AUTHORIZATION='Bearer ' + KEY)
        self.assertEqual(counts['status'], 200)
        self.assertEqual(sum(c['started'] for c in counts['data']['cells']), 0)

    def test_recruitment_exclusion_requires_key_and_allowed_origin(self):
        state = self.study.create('TEST', condition='text', consent=True,
            background=dict(experience='1_to_3', security_course='yes'))
        payload = dict(session_ids=[state['id']], excluded=True)
        for key in ('', 'Bearer wrong'):
            self.assertEqual(self.request('/api/recruitment', 'POST', payload,
                HTTP_AUTHORIZATION=key)['status'], 401)
        self.assertEqual(self.request('/api/recruitment', 'POST', payload,
            HTTP_AUTHORIZATION='Bearer ' + KEY, HTTP_ORIGIN='https://evil.example')['status'], 403)
        self.assertEqual(self.study.recruitment()['excluded'], 0)
        updated = self.request('/api/recruitment', 'POST', payload, HTTP_AUTHORIZATION='Bearer ' + KEY)
        self.assertEqual(updated['status'], 200)
        self.assertEqual(updated['data']['excluded'], 1)
        self.assertEqual(sum(c['started'] for c in updated['data']['cells']), 0)
        # Possession of a participant session token does not permit exclusion.
        self.assertEqual(self.request(f'/api/sessions/{state["id"]}/recruitment', 'POST', payload)['status'], 400)
        self.assertEqual(self.request('/api/recruitment', 'POST', dict(payload, excluded=False),
            HTTP_AUTHORIZATION='Bearer ' + KEY)['data']['excluded'], 0)

    def test_config_health_assets_and_sanitized_database_error(self):
        config = self.request('/api/config')['data']
        self.assertTrue(config['hosted'])
        self.assertEqual(config['app_mode'], 'demo')
        self.assertEqual(self.request('/healthz')['status'], 200)
        self.assertEqual(self.request('/')['status'], 200)
        self.assertEqual(self.request('/api/sessions/missing')['status'], 404)
        with patch.object(self.study, 'get', side_effect=RuntimeError('secret-database-password')):
            response = self.request('/api/sessions/example')
        self.assertEqual(response['status'], 503)
        self.assertNotIn('secret-database-password', json.dumps(response))

    def test_fail_closed_configuration_before_database_connection(self):
        valid = dict(DATABASE_URL='postgresql://example?sslmode=require', PUBLIC_ORIGIN=ORIGIN, RESEARCH_ACCESS_KEY=KEY)
        for changes in (dict(DATABASE_URL=''), dict(DATABASE_URL='postgresql://example'), dict(PUBLIC_ORIGIN=''), dict(RESEARCH_ACCESS_KEY='short'),
                        dict(PUBLIC_ORIGIN=ORIGIN + '/path'), dict(APP_MODE='invalid'),
                        dict(STUDY_MATERIALS='auto'), dict(APP_MODE='study'),
                        dict(STUDY_MATERIALS='selected', STUDY_MATERIALS_PATH='/missing-materials.json')):
            with self.subTest(changes=changes), patch('backend.hosted.Study') as study:
                with self.assertRaises(ValueError):
                    from_environment(dict(valid, **changes))
                study.assert_not_called()


if __name__ == '__main__':
    unittest.main()
