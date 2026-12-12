"""Hosted WSGI API. The loopback rehearsal server remains independent."""
import json
import secrets
from http import HTTPStatus
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from backend import signed_consent
from backend.study import ROOT, RecruitmentUnavailable, Study

ASSETS = {
    '/': ('index.html', 'text/html; charset=utf-8'),
    '/app.js': ('app.js', 'text/javascript; charset=utf-8'),
    '/style.css': ('style.css', 'text/css; charset=utf-8'),
}


def create_app(study, origins, research_key, mode='demo', *, consent_admin_key=None):
    if mode not in ('demo', 'study'):
        raise ValueError('APP_MODE must be demo or study.')
    if len(research_key) < 32:
        raise ValueError('RESEARCH_ACCESS_KEY must contain at least 32 characters.')
    origins = frozenset(origins)
    if not origins:
        raise ValueError('At least one public origin is required.')
    for origin in origins:
        parsed = urlsplit(origin)
        if (parsed.scheme != 'https' or not parsed.netloc or parsed.path or
                parsed.query or parsed.fragment or parsed.username or parsed.password):
            raise ValueError('Public origins must be HTTPS origins without paths.')

    consent_app = None
    if consent_admin_key is not None:
        if mode != 'study' or consent_admin_key == research_key:
            raise ValueError('Signed consent requires study mode and a separate consent reviewer key.')
        store = signed_consent.ConsentStore(study.connect)
        consent_app = signed_consent.create_app(store, origins, consent_admin_key)
        store.initialize()

    def application(environ, start_response):
        if consent_app is not None and environ.get('PATH_INFO') in signed_consent.ROUTES:
            return consent_app(environ, start_response)

        def send(status, body, mime='application/json'):
            data = json.dumps(body).encode() if mime == 'application/json' else body
            headers = [
                ('Content-Type', mime), ('Content-Length', str(len(data))),
                ('Cache-Control', 'no-store'), ('X-Content-Type-Options', 'nosniff'),
                ('Referrer-Policy', 'no-referrer'), ('X-Frame-Options', 'DENY'),
                ('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'"),
            ]
            start_response(f'{status} {HTTPStatus(status).phrase}', headers)
            return [data]

        def authorized():
            return secrets.compare_digest(
                environ.get('HTTP_AUTHORIZATION', ''), 'Bearer ' + research_key)

        path = environ.get('PATH_INFO', '/')
        method = environ.get('REQUEST_METHOD', 'GET')
        parts = path.strip('/').split('/')
        try:
            if method == 'GET':
                if path == '/healthz':
                    with study.connect() as db:
                        db.execute('SELECT 1')
                    return send(200, {'status': 'ok'})
                if path == '/api/config':
                    return send(200, dict(study.config(), hosted=True, app_mode=mode,
                                          signed_consent_enabled=consent_app is not None,
                                          storage_notice='Saved on the research server'))
                if path == '/api/demo':
                    return send(200, study.demo())
                if path == '/api/recruitment':
                    if not authorized():
                        return send(401, {'error': 'Researcher access key required.'})
                    return send(200, study.recruitment())
                if path == '/start-study' and consent_app is not None:
                    path = '/'
                if path in ASSETS:
                    name, mime = ASSETS[path]
                    return send(200, (ROOT / 'frontend' / name).read_bytes(), mime)
                if len(parts) in (3, 4) and parts[:2] == ['api', 'sessions']:
                    if len(parts) == 3:
                        return send(200, study.get(parts[2]))
                    if parts[3] == 'export':
                        if not authorized():
                            return send(401, {'error': 'Researcher access key required.'})
                        return send(200, study.export(parts[2]))
                return send(404, {'error': 'Not found'})
            if method != 'POST':
                return send(405, {'error': 'Method not allowed'})
            if environ.get('HTTP_ORIGIN') not in origins:
                return send(403, {'error': 'Request origin is not allowed.'})
            if environ.get('CONTENT_TYPE', '').split(';')[0].strip() != 'application/json':
                return send(415, {'error': 'Expected application/json.'})
            length = int(environ.get('CONTENT_LENGTH') or 0)
            if not 0 < length <= 16384:
                return send(413, {'error': 'Invalid request size.'})
            payload = json.loads(environ['wsgi.input'].read(length))
            if not isinstance(payload, dict):
                raise ValueError('Expected a JSON object.')
            if parts == ['api', 'recruitment']:
                if not authorized():
                    return send(401, {'error': 'Researcher access key required.'})
                result = study.update_recruitment(payload.get('session_ids'), payload.get('excluded'))
            elif parts == ['api', 'sessions']:
                result = study.create(background=payload.get('background'), consent=payload.get('consent'))
            elif len(parts) == 4 and parts[:2] == ['api', 'sessions']:
                result = study.act(parts[2], parts[3], payload)
            else:
                return send(404, {'error': 'Not found'})
            return send(200, result)
        except RecruitmentUnavailable as error:
            return send(409, {'error': str(error)})
        except KeyError:
            return send(404, {'error': 'Session not found.'})
        except (ValueError, TypeError, UnicodeError):
            return send(400, {'error': 'Invalid request or action. Check your entries and try again.'})
        except Exception:
            # Never expose connection strings, session state, or private materials.
            return send(503, {'error': 'Unable to access saved results. Please try again shortly.'})

    return application


def from_environment(env):
    database = env.get('DATABASE_URL', '')
    if not database.startswith(('postgres://', 'postgresql://')):
        raise ValueError('Hosted deployments require a PostgreSQL DATABASE_URL.')
    if parse_qs(urlsplit(database).query).get('sslmode', [''])[0] not in ('require', 'verify-ca', 'verify-full'):
        raise ValueError('Hosted database connections must require TLS (sslmode=require).')
    mode = env.get('APP_MODE', 'demo')
    selection = env.get('STUDY_MATERIALS', 'demo')
    if selection not in ('demo', 'selected'):
        raise ValueError('STUDY_MATERIALS must be demo or selected.')
    if mode == 'study' and selection != 'selected':
        raise ValueError('Participant study mode requires selected materials.')
    key = env.get('RESEARCH_ACCESS_KEY', '')
    origins = {o for o in (env.get('PUBLIC_ORIGIN', ''), env.get('RENDER_EXTERNAL_URL', '')) if o}
    # Validate settings before connecting to the database.
    create_app(None, origins, key, mode)
    materials = None
    if selection == 'selected':
        materials = Path(env.get('STUDY_MATERIALS_PATH', '/etc/secrets/selected_cases.json'))
        if not materials.is_file():
            raise ValueError('Selected study materials are missing; refusing demo fallback.')
    study = Study(database, materials, deployment_mode=mode)
    if mode == 'study' and study.config()['demo']:
        raise ValueError('Participant study mode cannot use synthetic materials.')
    return create_app(study, origins, key, mode, consent_admin_key=env.get('CONSENT_ADMIN_KEY'))
