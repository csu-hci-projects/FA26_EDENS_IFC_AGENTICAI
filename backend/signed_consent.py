"""Signed consent routes and storage, separate from study session records."""
import base64
import hmac
import json
import uuid
from datetime import date
from http import HTTPStatus
from pathlib import Path
from urllib.parse import parse_qs

FRONTEND = Path(__file__).resolve().parents[1] / 'frontend'
FORM_VERSION = '2026-11-18-signed-online'
FIELDS = ('decision', 'participant_name', 'signature', 'signed_on')
ROUTES = frozenset(('/consent', '/consent/recorded', '/consent/declined', '/consent/records'))


class ConsentStore:
    def __init__(self, connect):
        self.connect = connect

    def initialize(self):
        with self.connect() as db:
            db.execute('SELECT pg_advisory_xact_lock(56720261113)')
            db.execute('CREATE SCHEMA IF NOT EXISTS signed_consent')
            db.execute('''CREATE TABLE IF NOT EXISTS signed_consent.records (
                record_id UUID PRIMARY KEY,
                decision TEXT NOT NULL CHECK (decision IN ('yes', 'no')),
                participant_name TEXT NOT NULL,
                signature TEXT NOT NULL,
                signed_on DATE NOT NULL,
                form_version TEXT NOT NULL
            )''')

    def save(self, decision, participant_name, signature, signed_on):
        with self.connect() as db:
            db.execute('''INSERT INTO signed_consent.records
                (record_id, decision, participant_name, signature, signed_on, form_version)
                VALUES (%s, %s, %s, %s, %s, %s)''',
                (uuid.uuid4(), decision, participant_name, signature, signed_on, FORM_VERSION))

    def records(self):
        columns = (*FIELDS, 'form_version')
        with self.connect() as db:
            return [dict(zip(columns, row)) for row in db.execute(
                'SELECT decision, participant_name, signature, signed_on, form_version '
                'FROM signed_consent.records ORDER BY signed_on, participant_name')]


def create_app(store, origins, admin_key):
    if len(admin_key) < 32 or not admin_key.isascii():
        raise ValueError('Set a separate consent access key of at least 32 ASCII characters.')
    admin_credentials = ('consent:' + admin_key).encode('ascii')

    source = (FRONTEND / 'index.html').read_text()
    consent_body = source.split('<template id="study-consent">', 1)[1].split(
        '<h3>For paper or verbal consent</h3>', 1)[0]
    consent_body = consent_body.replace('Form version date: 11/18/2026',
                                        'Form version: ' + FORM_VERSION)
    consent_body = consent_body.replace(
        'We will use a participant code.',
        'This form collects your name, typed signature, date, and consent choice. '
        'The study team restricts access to these records. The study app assigns a '
        'participant code and receives no information from this signed form. '
        'The project does not keep a record matching your name to your study session.')
    if 'Form version: ' + FORM_VERSION not in consent_body or 'This form collects your name' not in consent_body:
        raise ValueError('Update the signed consent wording to match the current study form.')

    form = consent_body + '''
<form method="post" action="/consent">
    <fieldset><legend>Do you agree to take part?</legend>
        <div class="options">
            <label class="choice"><input type="radio" name="decision" value="yes" required> Yes</label>
            <label class="choice"><input type="radio" name="decision" value="no" required> No</label>
        </div>
    </fieldset>
    <label>Participant name<input type="text" name="participant_name" maxlength="150" required></label>
    <label>Participant signature (type your full name)<input type="text" name="signature" maxlength="150" required></label>
    <label>Date<input type="date" name="signed_on" required></label>
    <div class="actions"><button type="submit">Save consent decision</button></div>
</form></article>'''

    def page(title, content):
        return (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
                f'<meta name="viewport" content="width=device-width, initial-scale=1">'
                f'<title>{title}</title><link rel="stylesheet" href="/style.css"></head>'
                f'<body><main class="research-main">{content}</main></body></html>')

    def application(environ, start_response):
        def send(status, body='', mime='text/html; charset=utf-8', extra=(), *, referrer_policy='no-referrer'):
            data = body.encode('utf-8')
            headers = [('Content-Type', mime), ('Content-Length', str(len(data))),
                       ('Cache-Control', 'no-store'), ('Referrer-Policy', referrer_policy),
                       ('X-Content-Type-Options', 'nosniff'),
                       ('Content-Security-Policy', "default-src 'none'; style-src 'self'; "
                        "base-uri 'none'; form-action 'self'; frame-ancestors 'none'")]
            start_response(f'{status} {HTTPStatus(status).phrase}', [*headers, *extra])
            return [data]

        method, path = environ.get('REQUEST_METHOD'), environ.get('PATH_INFO')
        if method == 'GET':
            if path == '/consent':
                # no-referrer makes browsers send Origin: null on a native form POST.
                return send(200, page('Class project consent', form), referrer_policy='same-origin')
            if path == '/consent/recorded':
                return send(200, page('Consent recorded',
                    '<h1>Consent recorded</h1><p>Your signed consent was saved separately.</p>'
                    '<a class="button" rel="noreferrer" href="/start-study">Open the study</a>'))
            if path == '/consent/declined':
                return send(200, page('Decision recorded',
                    '<h1>Decision recorded</h1><p>You declined to participate. You may close this page.</p>'))
            if path == '/consent/records':
                scheme, _, encoded = environ.get('HTTP_AUTHORIZATION', '').partition(' ')
                try:
                    supplied = base64.b64decode(encoded, validate=True) if scheme.lower() == 'basic' else b''
                except ValueError:
                    supplied = b''
                if not hmac.compare_digest(supplied, admin_credentials):
                    return send(401, 'Consent reviewer credentials required.',
                                extra=(('WWW-Authenticate', 'Basic realm="Signed consent records", charset="UTF-8"'),))
                try:
                    body = json.dumps(store.records(), default=date.isoformat, ensure_ascii=False)
                except Exception:
                    return send(503, 'Consent records are temporarily unavailable.')
                return send(200, body, 'application/json; charset=utf-8',
                            (('Content-Disposition', 'attachment; filename="signed-consent.json"'),))
        if method == 'POST' and path == '/consent':
            if environ.get('HTTP_ORIGIN') not in origins:
                return send(403, 'Open the signed consent page directly and try again.')
            if environ.get('CONTENT_TYPE', '').split(';', 1)[0] != 'application/x-www-form-urlencoded':
                return send(415, 'Submit your decision from the signed consent page.')
            try:
                length = int(environ.get('CONTENT_LENGTH') or 0)
                if not 0 < length <= 8192:
                    raise ValueError('Invalid form size.')
                data = parse_qs(environ['wsgi.input'].read(length).decode('ascii'),
                                keep_blank_values=True, strict_parsing=True, max_num_fields=4,
                                errors='strict')
                if set(data) != set(FIELDS) or any(len(values) != 1 for values in data.values()):
                    raise ValueError('Invalid fields.')
                decision, name, signature, signed_on = (data[key][0].strip() for key in FIELDS)
                if decision not in ('yes', 'no') or any(
                        not 1 <= len(value) <= 150 or not value.isprintable() for value in (name, signature)):
                    raise ValueError('Invalid consent decision or signature.')
                signed_date = date.fromisoformat(signed_on)
                if signed_on != signed_date.isoformat():
                    raise ValueError('Invalid signature date.')
            except (ValueError, UnicodeError):
                return send(400, page('Check your consent form',
                    '<h1>Check your consent form</h1><p>Enter a decision, name, signature, and date.</p>'
                    '<p><a href="/consent">Return to the consent form</a></p>'))
            try:
                store.save(decision, name, signature, signed_date)
            except Exception:
                return send(503, page('Consent could not be saved',
                    '<h1>Consent could not be saved</h1><p>Go back and try again.</p>'))
            return send(303, extra=(('Location', '/consent/recorded' if decision == 'yes' else '/consent/declined'),))
        return send(404, 'Page not found.')

    return application
