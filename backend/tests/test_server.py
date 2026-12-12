import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from backend.server import read_research_key, serve


KEY = 'test-local-key-' + 'x' * 32


class LocalResearchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        private = self.root / 'data/private'
        private.mkdir(parents=True)
        self.keyfile = private / 'research-access.key'
        self.keyfile.write_text('  ' + KEY + '  \n\nOther key: unrelated-notes\n')
        annotations = self.root / 'data/annotations'
        annotations.mkdir()
        (annotations / 'library.json').write_text(json.dumps({'test_library': True}))

    def handler(self, research=True):
        database = self.root / 'results.db'
        database.touch()
        with patch('backend.server.ROOT', self.root), \
                patch('backend.server.Study') as study, \
                patch('backend.server.ThreadingHTTPServer') as server, \
                patch('backend.server.os.umask'), patch('builtins.print'):
            serve(database=database, research=research, materials='demo')
            handler = server.call_args.args[1].__new__(server.call_args.args[1])
            handler.send = Mock()
            # The handler resolves ROOT when serving a request, too.
            return handler, study.return_value

    def request(self, handler, path, key=KEY):
        handler.path = path
        handler.headers = {'Authorization': 'Bearer ' + key}
        handler.send.reset_mock()
        with patch('backend.server.ROOT', self.root):
            handler.do_GET()
        return handler.send.call_args.args

    def test_first_line_key_unlocks_library_and_scored_export_with_notes(self):
        handler, study = self.handler()
        self.assertEqual(self.request(handler, '/api/research'), (200, {'test_library': True}))
        study.export.return_value = {'scored': True}
        self.assertEqual(self.request(handler, '/api/sessions/example/export'), (200, {'scored': True}))
        study.export.assert_called_once_with('example')

    def test_wrong_and_missing_keys_remain_locked(self):
        handler, study = self.handler()
        for key in ('', 'wrong', 'Other key: unrelated-notes'):
            self.assertEqual(self.request(handler, '/api/research', key)[0], 401)
            self.assertEqual(self.request(handler, '/api/sessions/example/export', key)[0], 401)
        study.export.assert_not_called()
        self.assertIn('not recognized', self.request(handler, '/api/research', 'wrong')[1]['error'])

    def test_demo_and_protected_recruitment_routes(self):
        handler, study = self.handler()
        study.demo.return_value = {'cases': []}
        self.assertEqual(self.request(handler, '/api/demo'), (200, {'cases': []}))
        self.assertEqual(self.request(handler, '/api/recruitment', 'wrong')[0], 401)
        study.recruitment.assert_not_called()
        study.recruitment.return_value = {'target': 24}
        self.assertEqual(self.request(handler, '/api/recruitment'), (200, {'target': 24}))

    def test_recruitment_mutation_authentication_and_origin(self):
        for research, key, origin, expected in [(True, KEY, 'http://localhost:8000', 200),
                (True, 'wrong', 'http://localhost:8000', 401),
                (False, KEY, 'http://localhost:8000', 401),
                (True, KEY, 'https://evil.example', 403)]:
            handler, study = self.handler(research=research)
            payload = json.dumps(dict(session_ids=['example'], excluded=True)).encode()
            handler.path = '/api/recruitment'
            handler.headers = {'Authorization': 'Bearer ' + key, 'Origin': origin,
                               'Content-Length': str(len(payload))}
            handler.rfile = io.BytesIO(payload)
            study.update_recruitment.return_value = {'excluded': 1}
            handler.do_POST()
            self.assertEqual(handler.send.call_args.args[0], expected)
            if expected == 200:
                study.update_recruitment.assert_called_once_with(['example'], True)
            else:
                study.update_recruitment.assert_not_called()

    def test_disabled_research_remains_locked_with_correct_key(self):
        handler, study = self.handler(research=False)
        status, body = self.request(handler, '/api/research')
        self.assertEqual(status, 401)
        self.assertIn('disabled', body['error'])
        self.assertEqual(self.request(handler, '/api/sessions/example/export')[0], 401)
        study.export.assert_not_called()

    def test_invalid_first_line_cannot_be_padded_by_notes(self):
        for content in ('', '\n' + KEY, 'short\n' + KEY):
            self.keyfile.write_text(content)
            with self.assertRaisesRegex(ValueError, 'first line'):
                read_research_key(self.keyfile)


if __name__ == '__main__':
    unittest.main()
