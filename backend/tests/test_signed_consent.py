import base64
import io
import json
import unittest
from datetime import date
from unittest.mock import Mock, patch
from urllib.parse import urlencode

from backend.hosted import create_app
from backend.signed_consent import FORM_VERSION, ConsentStore

ORIGIN = 'https://consent.example.org'
STUDY = 'https://study.example.org/'
KEY = 'test-consent-key-' + 'x' * 32
RESEARCH_KEY = 'test-research-key-' + 'r' * 32
FIELDS = dict(decision='yes', participant_name='Alex Example', signature='Alex Example',
              signed_on='2026-11-13')


class SignedConsentTests(unittest.TestCase):
    def setUp(self):
        self.store = Mock()
        self.study = Mock()
        self.study.config.return_value = {}
        with patch('backend.signed_consent.ConsentStore', return_value=self.store):
            self.app = create_app(self.study, [ORIGIN], RESEARCH_KEY, 'study', consent_admin_key=KEY)
        self.store.initialize.assert_called_once()

    def request(self, path, method='GET', data=None, **headers):
        encoded = urlencode(data or {}).encode()
        environ = dict(PATH_INFO=path, REQUEST_METHOD=method, HTTP_ORIGIN=ORIGIN,
                       CONTENT_TYPE='application/x-www-form-urlencoded',
                       CONTENT_LENGTH=str(len(encoded)), **{'wsgi.input': io.BytesIO(encoded)})
        environ.update(headers)
        result = {}

        def start(status, response_headers):
            result.update(status=int(status.split()[0]), headers=dict(response_headers))

        result['body'] = b''.join(self.app(environ, start)).decode()
        return result

    def test_form_saves_then_opens_same_unlinked_study_url(self):
        form = self.request('/consent')
        self.assertEqual(form['status'], 200)
        self.assertEqual(form['headers']['Referrer-Policy'], 'same-origin')
        self.assertIn('This form collects your name', form['body'])
        self.assertNotIn('Open the study', form['body'])
        saved = self.request('/consent', 'POST', FIELDS)
        self.assertEqual(saved['status'], 303)
        self.assertEqual(saved['headers']['Location'], '/consent/recorded')
        self.store.save.assert_called_once_with('yes', 'Alex Example', 'Alex Example', date(2026, 11, 13))
        confirmation = self.request(saved['headers']['Location'])
        self.assertEqual(confirmation['headers']['Referrer-Policy'], 'no-referrer')
        self.assertIn('href="/start-study">Open the study', confirmation['body'])
        self.assertEqual(self.request('/start-study')['status'], 200)
        self.assertTrue(json.loads(self.request('/api/config')['body'])['signed_consent_enabled'])
        self.study.create.assert_not_called()
        self.assertNotIn('Alex Example', confirmation['body'])
        self.assertNotIn('Set-Cookie', confirmation['headers'])

    def test_decline_saves_without_a_study_link(self):
        saved = self.request('/consent', 'POST', dict(FIELDS, decision='no'))
        self.assertEqual(saved['headers']['Location'], '/consent/declined')
        self.store.save.assert_called_once_with('no', 'Alex Example', 'Alex Example', date(2026, 11, 13))
        self.assertNotIn('Open the study', self.request('/consent/declined')['body'])

    def test_revised_wording_and_version_are_served(self):
        body = self.request('/consent')['body']
        self.assertIn('Form version: 2026-11-18-signed-online', body)
        for wording in (
                'when additional resources prepared by the AI agent are also available.',
                'Complete six additional tasks on your own.',
                'You are currently enrolled at CSU.',
                'You have completed or are currently enrolled in at least one security-focused programming course.',
                'Digital data will be stored in restricted-access storage.',
                'The project does not keep a record matching your name to your study session.'):
            self.assertIn(wording, body)
        self.assertNotIn('previously taken courses at CSU', body)
        self.assertNotIn('introductory familiarity', body)
        self.assertNotIn('instead of collecting your name', body)

    def test_new_records_use_current_version_and_legacy_exports_are_preserved(self):
        db = Mock()
        connection = Mock()
        connection.__enter__ = Mock(return_value=db)
        connection.__exit__ = Mock(return_value=False)
        store = ConsentStore(lambda: connection)
        legacy = ('yes', 'Earlier Participant', 'Earlier Participant', date(2026, 11, 13),
                  '2026-11-13-signed-online')
        db.execute.return_value = [legacy]
        store.save('yes', 'Alex Example', 'Alex Example', date(2026, 11, 18))
        sql, values = db.execute.call_args.args
        self.assertIn('INSERT INTO signed_consent.records', sql)
        self.assertEqual(values[-1], FORM_VERSION)
        self.assertEqual(FORM_VERSION, '2026-11-18-signed-online')
        self.assertEqual(store.records(), [dict(zip(
            ('decision', 'participant_name', 'signature', 'signed_on', 'form_version'), legacy))])
        self.assertTrue(db.execute.call_args.args[0].startswith('SELECT'))

    def test_rejects_cross_origin_invalid_or_linkable_submissions(self):
        self.assertEqual(self.request('/consent', 'POST', FIELDS, HTTP_ORIGIN=STUDY)['status'], 403)
        self.assertEqual(self.request('/consent', 'POST', FIELDS, HTTP_ORIGIN='null')['status'], 403)
        for invalid in (dict(FIELDS, session_id='test'), dict(FIELDS, signature=' '),
                        dict(FIELDS, signed_on='2026-02-30')):
            self.assertEqual(self.request('/consent', 'POST', invalid)['status'], 400)
        self.store.save.assert_not_called()

    def test_records_require_the_separate_key(self):
        research_credentials = base64.b64encode(('consent:' + RESEARCH_KEY).encode()).decode()
        for auth in ('', 'Basic invalid', 'Bearer ' + KEY, 'Basic ' + research_credentials):
            self.assertEqual(self.request('/consent/records', HTTP_AUTHORIZATION=auth)['status'], 401)
        self.store.records.assert_not_called()
        self.store.records.return_value = [dict(FIELDS, signed_on=date(2026, 11, 13))]
        credentials = base64.b64encode(('consent:' + KEY).encode()).decode()
        records = self.request('/consent/records', HTTP_AUTHORIZATION='Basic ' + credentials)
        self.assertEqual(records['status'], 200)
        self.assertEqual(records['headers']['Cache-Control'], 'no-store')
        self.assertEqual(json.loads(records['body']), [FIELDS])

    def test_study_results_do_not_accept_consent_key(self):
        response = self.request('/api/sessions/example/export', HTTP_AUTHORIZATION='Bearer ' + KEY)
        self.assertEqual(response['status'], 401)
        self.study.export.assert_not_called()

    def test_feature_is_optional_and_requires_distinct_keys(self):
        self.app = create_app(self.study, [ORIGIN], RESEARCH_KEY, 'study')
        self.assertEqual(self.request('/consent')['status'], 404)
        self.assertEqual(self.request('/start-study')['status'], 404)
        self.assertFalse(json.loads(self.request('/api/config')['body'])['signed_consent_enabled'])
        with self.assertRaisesRegex(ValueError, 'separate consent reviewer key'):
            create_app(self.study, [ORIGIN], RESEARCH_KEY, 'study', consent_admin_key=RESEARCH_KEY)

    def test_failed_save_stays_on_consent_service(self):
        self.store.save.side_effect = RuntimeError('database secret')
        response = self.request('/consent', 'POST', FIELDS)
        self.assertEqual(response['status'], 503)
        self.assertNotIn('database secret', response['body'])
        self.assertNotIn('Location', response['headers'])


if __name__ == '__main__':
    unittest.main()
