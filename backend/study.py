"""Local study rehearsal engine. No network services or model credentials required."""
import copy
import json
import hashlib
import secrets
import random
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIONS = ('update', 'ignore', 'investigate')
DIMENSIONS = ('mental', 'physical', 'temporal', 'performance', 'effort', 'frustration')
PROTOCOL = 'six-case-shared-pool-v2'
EVIDENCE = ('context', 'description', 'finding', 'recommendation', 'trail', 'prior_knowledge', 'other')
RATING_SCALE_MAX = 5
PARTICIPANTS_PER_VERSION = 3
CONDITIONS = ('text', 'agent')
SESSION_IDLE_SECONDS = 90 * 60


class RecruitmentUnavailable(Exception):
    pass


# Incorrect positions within each version's six cases (the A–L assignment table).
SEED_PATTERNS = [[3, 4, 5], [3, 4, 5], [0, 1, 2], [0, 1, 2]]
VERSION_POSITIONS = [list(range(6)), list(range(6, 12)),
                     list(range(6)), list(range(6, 12))]


def schedule(version):
    # Orthogonal assignment and block order; all four versions have 6 + 6 trials.
    groups = [list(range(6)), list(range(6, 12))]
    if version // 2:
        groups.reverse()
    return [(i, 'agent' if (i // 6 + version % 2) % 2 else 'text')
            for group in groups for i in group]


class Study:
    def __init__(self, database, materials=None, case_ids=None, deployment_mode='local'):
        self.database = str(database)
        self.deployment_mode = deployment_mode
        self.postgres = self.database.startswith(('postgres://', 'postgresql://'))
        self.parameter = '%s' if self.postgres else '?'
        self.legacy = json.loads((ROOT / 'data/study/demo_cases.json').read_text())
        self.cases = json.loads(Path(materials).read_text()) if materials else self.legacy
        self.validate(self.cases)
        self.material_hash = hashlib.sha256(json.dumps(self.cases, sort_keys=True).encode()).hexdigest()
        # A reproducible release assignment; never resplit on server restart or session start.
        self.case_ids = case_ids or [c['id'] for c in self.cases['trials']]
        available = {c['id'] for c in self.cases['trials']}
        if len(self.case_ids) != 12 or set(self.case_ids) != available:
            raise ValueError('Pool assignment requires all twelve distinct case IDs.')
        shuffled = list(self.case_ids)
        random.Random(56720261018).shuffle(shuffled)
        self.case_pools = dict(text=list(shuffled), agent=list(shuffled))
        self.version_cases = [[shuffled[i] for i in positions] for positions in VERSION_POSITIONS]
        self.design_hash = hashlib.sha256(json.dumps(dict(protocol=PROTOCOL,
            materials=self.material_hash, pools=self.case_pools, versions=self.version_cases, patterns=SEED_PATTERNS), sort_keys=True).encode()).hexdigest()
        self.initialize_storage()

    def initialize_storage(self):
        with self.connect() as db:
            self.begin_write(db)
            db.execute('CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, state TEXT NOT NULL)')
            db.execute('''CREATE TABLE IF NOT EXISTS assignment_policies (
                scope TEXT PRIMARY KEY, t2_catchup_complete INTEGER NOT NULL
            )''')
            db.execute('''CREATE TABLE IF NOT EXISTS consent_records (
                session_id TEXT PRIMARY KEY REFERENCES sessions(id) ON DELETE CASCADE,
                consent_at DOUBLE PRECISION NOT NULL
            )''')
            legacy_rows = db.execute("SELECT id, state FROM sessions WHERE state LIKE '%\"consent_at\"%'").fetchall()
            for sid, raw in legacy_rows:
                state = json.loads(raw)
                if 'consent_at' not in state:
                    continue
                self.record_consent(db, sid, state.pop('consent_at'))
                db.execute(f'UPDATE sessions SET state={self.parameter} WHERE id={self.parameter}',
                           (json.dumps(state), sid))

    def record_consent(self, db, sid, consent_at):
        db.execute(f'INSERT INTO consent_records (session_id, consent_at) VALUES ({self.parameter}, {self.parameter})',
                   (sid, consent_at))

    @staticmethod
    def validate(materials):
        trials = materials['trials']
        if len(trials) != 12 or len({c['id'] for c in trials}) != 12:
            raise ValueError('Materials require twelve distinct scenarios.')
        if sum(c.get('seeded_error', i in (1, 4, 8)) for i, c in enumerate(trials)) != 3:
            raise ValueError('Exactly three recommendations must be seeded errors.')
        for c in [materials['practice'], *trials]:
            if c['ground_truth'] not in ACTIONS or c['incorrect'] not in ACTIONS or c['incorrect'] == c['ground_truth']:
                raise ValueError('Invalid scenario response keys.')
            for key in ('id', 'title', 'context', 'description', 'finding', 'trail'):
                if not c.get(key):
                    raise ValueError('Incomplete scenario: ' + key)

    def config(self):
        return dict(release=self.cases.get('release', 'demo-v1'),
                    material_hash=self.material_hash, demo=self.cases.get('demo', True),
                    material_status=self.cases['material_status'], protocol=PROTOCOL,
                    design_hash=self.design_hash, ready=True)

    def demo(self):
        """Unrecorded feature exploration; never creates a participant session."""
        return dict(cases=[self.present_case(c, 'agent', False)
                           for c in self.cases['trials']])

    @staticmethod
    def present_case(case, condition, seeded):
        result = {k: copy.deepcopy(case[k]) for k in
                  ('id', 'title', 'context', 'description', 'finding')}
        if 'cvss' in case:
            result['cvss'] = copy.deepcopy(case['cvss'])
        result['recommendation'] = case['incorrect'] if seeded else case['ground_truth']
        if condition == 'agent':
            result['trail'] = copy.deepcopy(case['trail'])
        return result

    def current_recruitment_session(self, state):
        return (state.get('design_hash') == self.design_hash and
                state.get('deployment_mode', 'local') == self.deployment_mode)

    @staticmethod
    def phase_at(state, now):
        phase = state['phase']
        if ('trial_plan' in state and phase not in ('complete', 'withdrawn') and
                now - state.get('last_activity_at', state['created_at']) >= SESSION_IDLE_SECONDS):
            return 'withdrawn'
        return phase

    def recruitment(self):
        """Researcher-only counts and session controls for this release/deployment."""
        cells = [dict(condition=c, version=v + 1, target=PARTICIPANTS_PER_VERSION,
                      started=0, complete=0, withdrawn=0, active=0)
                      for c in CONDITIONS for v in range(4)]
        sessions = []
        now = time.time()
        with self.connect() as db:
            for row in db.execute('SELECT state FROM sessions'):
                s = json.loads(row[0])
                if not self.current_recruitment_session(s):
                    continue
                excluded = bool(s.get('recruitment_excluded', False))
                phase = self.phase_at(s, now)
                sessions.append(dict(id=s['id'], participant=s['participant'],
                    condition=s['condition'], version=s['version'] + 1,
                    phase=phase, created_at=s['created_at'], excluded=excluded))
                if excluded:
                    continue
                cell = cells[(0 if s['condition'] == 'text' else 4) + s['version']]
                cell['started'] += 1
                cell[phase if phase in ('complete', 'withdrawn') else 'active'] += 1
        return dict(target=24, per_condition=12, per_version=PARTICIPANTS_PER_VERSION,
                    deployment_mode=self.deployment_mode, synthetic=self.cases.get('demo', True),
                    cells=cells, sessions=sorted(sessions, key=lambda s: s['created_at'], reverse=True),
                    excluded=sum(s['excluded'] for s in sessions))

    def update_recruitment(self, session_ids, excluded):
        """Reversibly exclude selected sessions from counts and future allocation."""
        if (type(excluded) is not bool or not isinstance(session_ids, list) or
                not 1 <= len(session_ids) <= 200 or
                any(not isinstance(sid, str) or not sid or len(sid) > 100 for sid in session_ids)):
            raise ValueError('Choose 1–200 sessions and an exclusion status.')
        with self.connect() as db:
            self.begin_write(db)
            selected = [self.load(sid, db) for sid in set(session_ids)]
            if any(not self.current_recruitment_session(s) for s in selected):
                raise ValueError('Only sessions from the current release and deployment can be changed.')
            for s in selected:
                if bool(s.get('recruitment_excluded', False)) == excluded:
                    continue
                s['recruitment_excluded'] = excluded
                s.setdefault('recruitment_history', []).append(dict(excluded=excluded, at=time.time()))
                db.execute(f'UPDATE sessions SET state={self.parameter} WHERE id={self.parameter}',
                           (json.dumps(s), s['id']))
        return self.recruitment()

    @contextmanager
    def connect(self):
        if self.postgres:
            import psycopg
            with psycopg.connect(self.database, connect_timeout=10) as db:
                db.execute("SET LOCAL statement_timeout = '15s'")
                yield db
            return
        db = sqlite3.connect(self.database)
        try:
            db.execute('PRAGMA foreign_keys = ON')
            with db:
                yield db
        finally:
            db.close()

    def begin_write(self, db):
        if self.postgres:
            # Serialize assignment counts and read/modify/write operations across
            # processes. Transaction-scoped locks also work with pooled Neon URLs.
            db.execute('SELECT pg_advisory_xact_lock(56720261018)')
        else:
            db.execute('BEGIN IMMEDIATE')

    def create(self, participant=None, version=None, condition=None, background=None, consent=None):
        random_condition = condition is None and participant is None and version is None
        new = condition is not None or random_condition
        auto_assign = new and participant is None
        if not auto_assign and (not isinstance(participant, str) or not participant or len(participant) > 40):
            raise ValueError('Enter a participant code of 1–40 characters.')
        if condition is not None and condition not in CONDITIONS:
            raise ValueError('Select T1 (text) or T2 (agent).')
        if new and consent is not True:
            raise ValueError('Please acknowledge voluntary participation before starting.')
        if new and (not isinstance(background, dict) or set(background) != {'experience', 'security_course'} or
                    background['experience'] not in ('less_than_1', '1_to_3', 'more_than_3') or
                    background['security_course'] not in ('yes', 'no')):
            raise ValueError('Complete the background questions.')
        if not new and (type(version) is not int or version not in range(4)):
            raise ValueError('Version must be 0–3.')
        state = dict(id=secrets.token_urlsafe(24), participant=participant, version=version,
                     deployment_mode=self.deployment_mode,
                     phase='practice', cursor=0, responses=[], workload=[], events=[],
                     started=None, opened=False, created_at=time.time(), demo=self.cases.get('demo', True),
                     materials=copy.deepcopy(self.cases), material_version=self.config())
        with self.connect() as db:
            if new:
                self.begin_write(db)
                now = time.time()
                state['created_at'] = now
                completed = {c: [0] * 4 for c in CONDITIONS}
                occupied = {c: [0] * 4 for c in CONDITIONS}
                used_codes = set()
                for row in db.execute('SELECT state FROM sessions'):
                    previous = json.loads(row[0])
                    if auto_assign:
                        used_codes.add(previous['participant'])
                    if (not self.current_recruitment_session(previous) or
                            previous.get('recruitment_excluded', False)):
                        continue
                    phase = self.phase_at(previous, now)
                    previous_condition, previous_version = previous['condition'], previous['version']
                    if phase == 'complete':
                        completed[previous_condition][previous_version] += 1
                    if phase != 'withdrawn':
                        occupied[previous_condition][previous_version] += 1
                if random_condition:
                    available = {c: [v for v, count in enumerate(counts)
                                     if count < PARTICIPANTS_PER_VERSION]
                                 for c, counts in occupied.items()}
                    conditions = [c for c in CONDITIONS if available[c]]
                    if not conditions:
                        if all(count >= PARTICIPANTS_PER_VERSION for counts in completed.values() for count in counts):
                            raise RecruitmentUnavailable('The study has reached its completion target. Thank you for your interest.')
                        raise RecruitmentUnavailable('All study spots are currently taken. Please try again later.')
                    # Catch T2 up once per release/deployment, then permanently
                    # return to random condition assignment, including after restart.
                    scope = json.dumps([self.design_hash, self.deployment_mode])
                    policy = db.execute(
                        f'SELECT t2_catchup_complete FROM assignment_policies WHERE scope={self.parameter}',
                        (scope,)).fetchone()
                    catchup_complete = bool(policy[0]) if policy else False
                    if not catchup_complete and sum(occupied['agent']) >= sum(occupied['text']):
                        catchup_complete = True
                    if policy is None:
                        db.execute(f'INSERT INTO assignment_policies VALUES ({self.parameter}, {self.parameter})',
                                   (scope, int(catchup_complete)))
                    elif catchup_complete and not policy[0]:
                        db.execute(f'UPDATE assignment_policies SET t2_catchup_complete=1 WHERE scope={self.parameter}',
                                   (scope,))
                    catching_up = not catchup_complete and 'agent' in conditions
                    condition = 'agent' if catching_up else secrets.choice(conditions)
                    versions = available[condition]
                    counts = occupied[condition]
                    state['assignment_method'] = ('t2_catchup' if catching_up
                                                  else 'random_available_condition')
                else:
                    versions = range(4)
                    counts = completed[condition]
                fewest = min(counts[v] for v in versions)
                state['version'] = secrets.choice([v for v in versions if counts[v] == fewest])
                if auto_assign:
                    code = 'P-' + secrets.token_hex(6).upper()
                    while code in used_codes:
                        code = 'P-' + secrets.token_hex(6).upper()
                    state['participant'] = code
                by_id = {c['id']: c for c in self.cases['trials']}
                pool = self.version_cases[state['version']]
                order = list(range(6))
                random.SystemRandom().shuffle(order)
                state.update(protocol=PROTOCOL, design_hash=self.design_hash, condition=condition,
                    background=copy.deepcopy(background),
                    case_pools=copy.deepcopy(self.case_pools), version_cases=copy.deepcopy(self.version_cases), seed_patterns=copy.deepcopy(SEED_PATTERNS),
                    trial_plan=[dict(case_id=pool[i], condition=condition,
                        seeded=i in SEED_PATTERNS[state['version']]) for i in order])
                state['materials']['trials'] = [copy.deepcopy(by_id[cid]) for cid in pool]
            db.execute(f'INSERT INTO sessions VALUES ({self.parameter}, {self.parameter})', (state['id'], json.dumps(state)))
            if new:
                self.record_consent(db, state['id'], state['created_at'])
        return self.public(state)

    def load(self, sid, db):
        row = db.execute(f'SELECT state FROM sessions WHERE id={self.parameter}', (sid,)).fetchone()
        if not row:
            raise KeyError('Session not found.')
        return json.loads(row[0])

    def case(self, state):
        materials = state.get('materials', self.legacy)
        if state['phase'] == 'confidence':
            response = state['responses'][-1]
            case = materials['practice'] if response['practice'] else next(
                c for c in materials['trials'] if c['id'] == response['case_id'])
            return case, response['condition'], response['seeded']
        if state['phase'] == 'practice':
            return materials['practice'], state.get('condition', 'agent'), False
        if 'trial_plan' in state:
            trial = state['trial_plan'][state['cursor']]
            case = next(c for c in materials['trials'] if c['id'] == trial['case_id'])
            return case, trial['condition'], trial['seeded']
        index, condition = schedule(state['version'])[state['cursor']]
        case = materials['trials'][index]
        return case, condition, case.get('seeded_error', index in (1, 4, 8))

    def public(self, state):
        phase = self.phase_at(state, time.time())
        result = {k: state[k] for k in ('id', 'participant', 'version', 'phase', 'cursor')}
        if phase != state['phase']:
            result.update(phase=phase, expired=True)
        if phase == 'confidence':
            result['submitted_decision'] = state['responses'][-1]['decision']
            result['rating_scale_max'] = RATING_SCALE_MAX
        if 'trial_plan' in state:
            result.update(protocol=state['protocol'], total_trials=6, condition=state['condition'])
            if phase not in ('complete', 'withdrawn'):
                result.update(timing=self.response_timing(state),
                    case_seconds=state['responses'][-1]['seconds'] if state['responses'] else None,
                    last_practice=bool(state['responses'] and state['responses'][-1]['practice']),
                    started_at=state['started'])
        if phase in ('practice', 'trial', 'confidence'):
            case, condition, seeded = self.case(state)
            result['case'] = self.present_case(case, condition, seeded)
            result['condition'] = condition
        elif phase == 'workload':
            result['condition'] = state['responses'][-1]['condition']
        return result

    @staticmethod
    def response_timing(state):
        rows = [r for r in state['responses'] if not r['practice']]
        total = round(sum(r['seconds'] for r in rows), 3)
        return dict(total_seconds=total, completed=len(rows),
                    average_seconds=round(total / len(rows), 3) if rows else None)

    def get(self, sid):
        with self.connect() as db:
            return self.public(self.load(sid, db))

    def act(self, sid, action, payload):
        with self.connect() as db:
            self.begin_write(db)
            s = self.load(sid, db)
            phase = s['phase']
            now = time.time()
            if self.phase_at(s, now) != phase:
                return self.public(s)
            if action == 'visible' and phase in ('practice', 'trial'):
                if s['started'] is None:
                    s['started'] = now
            elif action == 'trail' and phase in ('practice', 'trial', 'confidence'):
                _, condition, _ = self.case(s)
                if condition != 'agent' or payload.get('event') not in ('open', 'close'):
                    raise ValueError('Invalid trail event.')
                if phase != 'confidence':
                    s['opened'] |= payload['event'] == 'open'
                s['events'].append(dict(phase=phase, cursor=s['cursor'], event=payload['event'], at=now))
            elif action == 'summary' and phase in ('practice', 'trial', 'confidence'):
                case, condition, _ = self.case(s)
                step = payload.get('step')
                if (condition != 'agent' or type(step) is not int or
                        not 0 <= step < len(case['trail']) or
                        not case['trail'][step].get('summary') or
                        payload.get('event') not in ('open', 'close')):
                    raise ValueError('Invalid evidence summary event.')
                s['events'].append(dict(phase=phase, cursor=s['cursor'],
                    case_id=case['id'], kind='evidence_summary', step=step,
                    event=payload['event'], at=now))
            elif action == 'decision' and phase in ('practice', 'trial'):
                decision = payload.get('decision')
                if decision not in ACTIONS or s['started'] is None:
                    raise ValueError('Show the scenario and select a response first.')
                case, condition, seeded = self.case(s)
                recommendation = case['incorrect'] if seeded else case['ground_truth']
                accepted = decision == recommendation
                s['responses'].append(dict(case_id=case['id'], practice=phase == 'practice',
                    condition=condition, decision=decision, recommendation=recommendation,
                    ground_truth=case['ground_truth'], seeded=seeded,
                    correct=decision == case['ground_truth'], accepted=accepted,
                    reliance=('over_reliance' if accepted else 'appropriate_skepticism') if seeded
                    else ('appropriate_reliance' if accepted else 'under_reliance'),
                    seconds=round(now - s['started'], 3), trail_opened=s['opened'], submitted_at=now))
                if 'trial_plan' in s:
                    s['started'] = None
                s['phase'] = 'confidence'
            elif action == 'confidence' and phase == 'confidence':
                value = payload.get('confidence')
                rating_range = range(1, RATING_SCALE_MAX + 1)
                if type(value) is not int or value not in rating_range:
                    raise ValueError(f'Confidence must be 1–{RATING_SCALE_MAX}.')
                if 'trial_plan' in s:
                    reason, evidence, influence = payload.get('reason'), payload.get('evidence'), payload.get('influence')
                    allowed = set(EVIDENCE) - ({'trail'} if s['condition'] == 'text' else set())
                    if (not isinstance(reason, str) or not reason.strip() or len(reason) > 3000 or
                            not isinstance(evidence, list) or not evidence or
                            any(not isinstance(e, str) or e not in allowed for e in evidence) or
                            type(influence) is not int or influence not in rating_range):
                        raise ValueError(f'Provide a reason, information used, and AI influence rating (1–{RATING_SCALE_MAX}).')
                    s['responses'][-1].update(reason=reason.strip(), evidence=sorted(set(evidence)),
                        influence=influence, questionnaire_seconds=round(now - s['responses'][-1]['submitted_at'], 3))
                s['responses'][-1].update(confidence=value, rating_scale_max=RATING_SCALE_MAX)
                s['started'], s['opened'] = None, False
                if s['responses'][-1]['practice']:
                    s['phase'] = 'trial'
                else:
                    s['cursor'] += 1
                    s['phase'] = 'workload' if s['cursor'] in (6, 12) else 'trial'
            elif action == 'workload' and phase == 'workload':
                ratings = payload.get('ratings', {})
                if set(ratings) != set(DIMENSIONS) or any(type(v) is not int or not 0 <= v <= 100 for v in ratings.values()):
                    raise ValueError('Rate all six workload dimensions from 0 to 100.')
                s['workload'].append(dict(condition=s['responses'][-1]['condition'], ratings=ratings,
                                          raw_tlx=sum(ratings.values()) / 6))
                s['phase'] = ('feedback' if 'trial_plan' in s else 'trial') if s['cursor'] == 6 else 'complete'
            elif action == 'feedback' and phase == 'feedback':
                feedback = payload.get('feedback', '')
                if not isinstance(feedback, str) or len(feedback) > 5000:
                    raise ValueError('Feedback must be at most 5000 characters.')
                s['feedback'] = feedback.strip()
                s['phase'] = 'complete'
            elif action == 'withdraw' and phase not in ('complete', 'withdrawn'):
                s['phase'] = 'withdrawn'
            else:
                raise ValueError('This action is not available at the current step.')
            if 'trial_plan' in s:
                s['last_activity_at'] = now
            db.execute(f'UPDATE sessions SET state={self.parameter} WHERE id={self.parameter}', (json.dumps(s), sid))
            return self.public(s)

    def export(self, sid):
        with self.connect() as db:
            s = self.load(sid, db)
        phase = self.phase_at(s, time.time())
        if phase != s['phase']:
            s.update(phase=phase, expired=True)
        if s['phase'] not in ('complete', 'withdrawn'):
            raise ValueError('Export is available after completion or withdrawal.')
        s.pop('materials', None)  # Full authoring records never leave through session export.
        if 'trial_plan' in s:
            s['timing'] = self.response_timing(s)
        s['summary'] = {}
        for condition in ('text', 'agent'):
            rows = [r for r in s['responses'] if not r['practice'] and r['condition'] == condition]
            wrong = [r for r in rows if r['seeded']]
            right = [r for r in rows if not r['seeded']]
            s['summary'][condition] = dict(n=len(rows),
                accuracy=sum(r['correct'] for r in rows) / len(rows) if rows else None,
                incorrect_rejection=sum(not r['accepted'] for r in wrong) / len(wrong) if wrong else None,
                correct_acceptance=sum(r['accepted'] for r in right) / len(right) if right else None)
        return s
