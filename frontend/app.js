const app = document.querySelector('#app');
const error = document.querySelector('#error');
const labels = {update: 'Update / remediate', ignore: 'Ignore', investigate: 'Investigate further'};
let state;
let config;
let trailWrites = Promise.resolve();
let busy = false;
const esc = value => String(value).replace(/[&<>"']/g, c => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;'
}[c]));

async function api(path, data) {
    const response = await fetch(path, data === undefined ? {} : {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(data)
    });
    const value = await response.json();
    if (!response.ok) throw new Error(value.error || 'Unable to save. Try again.');
    return value;
}

function showError(e) {
    error.hidden = false;
    error.textContent = e.message;
}

function progress() {
    const phase = state?.phase;
    document.querySelector('#progress').innerHTML = [['Welcome', !phase], ['Practice', phase === 'practice'], ['Response trials', ['trial', 'confidence'].includes(phase)], ['Workload and feedback', ['workload', 'feedback'].includes(phase)], ['Session complete', phase === 'complete']].map(([name, active], i) => `<div class="${active ? 'active' : ''}">0${i + 1} &nbsp; ${name}</div>`).join('');
}

function home(message = '') {
    state = null;
    error.hidden = true;
    document.querySelector('.demo').textContent = 'PROTOTYPE';
    document.querySelector('#progress').innerHTML = '';
    app.innerHTML = `<div class="eyebrow">HUMAN-CENTERED VULNERABILITY ANALYSIS</div>
<h1>Select version</h1>
<p id="mode-message" role="status" tabindex="-1" hidden></p>
<div class="card"><h2>Demo</h2><p>Explore the findings, recommendations, agent assisted trails, and evidence summaries. Switch between T1 and T2 and try the decision controls. No experiment runs and no responses or interactions are saved.</p><button id="demo-mode">Explore the prototype →</button></div>
<div class="card"><h2>Experiment</h2><p>Complete a practice case, six trials, questionnaires, workload ratings, and final feedback. Responses and interactions are recorded.</p>${config.demo || config.app_mode === 'demo' ? '' : '<p>Study target: 24 participants · 12 in T1 (CVE-Text Based) · 12 in T2 (Agent Assisted Findings) · Three completed participants per version in each condition.</p>'}<button id="experiment-mode">Review consent form →</button></div>
<details><summary>Researcher results and recruitment</summary><div class="panel-body"><p>Target: three completed participants in each of the eight condition/version combinations. The app fills open spots across conditions and versions.</p><label>Researcher access key<input id="recruitment-key" type="password" autocomplete="off"></label><button id="recruitment">View / refresh counts</button><div id="recruitment-counts" aria-live="polite"></div></div></details>`;
    document.querySelector('#demo-mode').onclick = () => demo().catch(showError);
    document.querySelector('#experiment-mode').onclick = config.signed_consent_enabled
        ? () => window.location.assign('/consent')
        : consent;
    if (message) {
        const status = document.querySelector('#mode-message');
        status.hidden = false;
        status.textContent = message;
        status.focus();
    }
    document.querySelector('#recruitment').onclick = async () => {
        const input = document.querySelector('#recruitment-key');
        const container = document.querySelector('#recruitment-counts');
        const key = input.value.trim();
        input.value = '';
        container.innerHTML = '';
        try {
            const data = await researcherData('/api/recruitment', key);
            if (!input.isConnected) return;
            renderRecruitment(data, key);
        } catch (e) { if (input.isConnected) showError(e); }
    };
}

function renderRecruitment(data, key) {
    const container = document.querySelector('#recruitment-counts');
    container.innerHTML = `<button class="secondary" id="lock-results">Lock researcher access</button><p>${data.synthetic || data.deployment_mode === 'demo' ? 'Rehearsal counts · excluded from participant analysis.' : 'Current study release and deployment.'}</p><div class="table-scroll"><table><thead><tr><th>Condition</th><th>Version</th><th>Completed / target</th><th>Active</th><th>Withdrawn</th><th>Started</th></tr></thead><tbody>${data.cells.map(c => `<tr><td>${c.condition === 'text' ? 'T1' : 'T2'}</td><td>V${c.version}</td><td>${c.complete} / ${c.target}</td><td>${c.active}</td><td>${c.withdrawn}</td><td>${c.started}</td></tr>`).join('')}</tbody></table></div>
<h3>Manage counted sessions</h3><p>Exclude test sessions to remove them from all counts and future version balancing. Logs stay available, and excluded sessions can be restored. Reset counts excludes every currently listed, included session in this release and deployment; new sessions will count normally.</p><p>${data.excluded} session(s) excluded.</p>
<div class="actions"><button class="secondary" id="exclude-sessions">Exclude selected</button><button class="secondary" id="restore-sessions">Restore selected</button><button class="secondary" id="reset-counts" ${data.sessions.some(s => !s.excluded) ? '' : 'disabled'}>Reset counts</button></div>
<div class="table-scroll"><table><thead><tr><th>Select</th><th>Participant</th><th>Started</th><th>Condition</th><th>Version</th><th>Phase</th><th>Count status</th><th>Results</th></tr></thead><tbody>${data.sessions.map(s => `<tr><td><input type="checkbox" name="recruitment-session" value="${esc(s.id)}" aria-label="Select ${esc(s.participant)} · ${esc(new Date(s.created_at * 1000).toLocaleString())}"></td><td>${esc(s.participant)}</td><td>${esc(new Date(s.created_at * 1000).toLocaleString())}</td><td>${s.condition === 'text' ? 'T1' : 'T2'}</td><td>V${s.version}</td><td>${esc(s.phase)}</td><td>${s.excluded ? 'Excluded' : 'Included'}</td><td>${['complete', 'withdrawn'].includes(s.phase) ? `<button class="secondary" data-view-session="${esc(s.id)}">View results</button>` : 'Available after completion or withdrawal'}</td></tr>`).join('')}</tbody></table></div><div id="researcher-session"></div>`;
    document.querySelector('#lock-results').onclick = () => home();
    container.querySelectorAll('[data-view-session]').forEach(button => {
        button.onclick = async () => {
            try {
                const result = await researcherData(`/api/sessions/${button.dataset.viewSession}/export`, key);
                if (!button.isConnected) return;
                document.querySelector('#researcher-session').innerHTML = '<div class="actions"><button id="download-result">Download session JSON ↓</button><button class="secondary" id="close-result">Close results</button></div><div id="session-log"></div>';
                showSessionLog(result);
                document.querySelector('#download-result').onclick = () => downloadSession(result);
                document.querySelector('#close-result').onclick = () => { document.querySelector('#researcher-session').innerHTML = ''; };
            } catch (e) { if (button.isConnected) showError(e); }
        };
    });
    const update = async (excluded, reset = false) => {
        const ids = reset ? data.sessions.filter(s => !s.excluded).map(s => s.id)
            : [...container.querySelectorAll('[name="recruitment-session"]:checked')].map(input => input.value);
        if (!ids.length) { showError(new Error('Select at least one session.')); return; }
        const buttons = [document.querySelector('#recruitment'), ...container.querySelectorAll('button')]
            .map(button => ({button, disabled: button.disabled}));
        buttons.forEach(({button}) => button.disabled = true);
        try {
            const updated = await researcherData('/api/recruitment', key, {session_ids: ids, excluded});
            if (!container.isConnected) return;
            renderRecruitment(updated, key);
        } catch (e) { if (container.isConnected) showError(e); }
        finally { buttons.forEach(({button, disabled}) => button.disabled = disabled); }
    };
    document.querySelector('#exclude-sessions').onclick = () => update(true);
    document.querySelector('#restore-sessions').onclick = () => update(false);
    document.querySelector('#reset-counts').onclick = () => update(true, true);
}

async function researcherData(path, key, payload) {
    error.hidden = true;
    const response = await fetch(path, {
        method: payload === undefined ? 'GET' : 'POST',
        headers: {Authorization: 'Bearer ' + key.trim(), ...(payload === undefined ? {} : {'Content-Type': 'application/json'})},
        ...(payload === undefined ? {} : {body: JSON.stringify(payload)})
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error);
    return data;
}

async function demo() {
    const data = await api('/api/demo');
    state = null;
    error.hidden = true;
    document.querySelector('.demo').textContent = 'DEMO · NO RECORDING';
    document.querySelector('#progress').innerHTML = '<div class="active">Feature exploration</div>';
    app.innerHTML = `<div class="eyebrow">DEMO MODE</div><h1>Explore vulnerability decisions.</h1><p>No participant session is running. Try both interfaces, expand evidence, and select a response.</p><div class="card row"><label>Condition<select id="demo-condition"><option value="text">T1 · CVE text only</option><option value="agent">T2 · Agent assisted documentation</option></select></label><label>Case<select id="demo-case">${data.cases.map((c, i) => `<option value="${i}">${esc(c.id)}</option>`).join('')}</select></label></div><div id="demo-content"></div><div class="actions"><button class="secondary" id="demo-home">Back to modes</button></div>`;
    const draw = () => {
        const c = {...data.cases[Number(document.querySelector('#demo-case').value)]};
        if (document.querySelector('#demo-condition').value === 'text') delete c.trail;
        document.querySelector('#demo-content').innerHTML = `<h2>${esc(c.title)}</h2>${caseContent(c)}<fieldset><legend>What should the developer do?</legend><div class="options">${Object.entries(labels).map(([value, label]) => `<label class="choice"><input type="radio" name="demo-decision" value="${value}">${label}</label>`).join('')}</div></fieldset><p id="demo-response" role="status">Demo selections are not saved.</p>`;
        document.querySelectorAll('[name="demo-decision"]').forEach(input => input.onchange = () => {
            document.querySelector('#demo-response').textContent = 'Selected: ' + labels[input.value] + '. In experiment mode, submission locks the decision and opens the post-case questionnaire.';
        });
    };
    document.querySelector('#demo-condition').onchange = draw;
    document.querySelector('#demo-case').onchange = draw;
    document.querySelector('#demo-home').onclick = () => home();
    draw();
}

function consent() {
    state = null;
    error.hidden = true;
    document.querySelector('#progress').innerHTML = '<div class="active">Consent</div>';
    document.querySelector('.demo').textContent = config.demo || config.app_mode === 'demo' ? 'EXPERIMENT · REHEARSAL' : 'EXPERIMENT MODE';
    app.replaceChildren(document.querySelector('#study-consent').content.cloneNode(true));
    document.querySelector('#consent-title').focus();
    document.querySelector('#accept-consent').onclick = () => intro(true);
    document.querySelector('#decline-consent').onclick = () => home('You declined to participate. No new experiment session was started.');
}

function intro(agreed) {
    progress();
    app.innerHTML = `<div class="eyebrow" xmlns="http://www.w3.org/1999/html">HUMAN-CENTERED VULNERABILITY ANALYSIS</div>
<h1 id="setup-title" tabindex="-1">From findings to informed decisions.</h1>
<p class="lead">Review a vulnerability assessment, inspect the available evidence, and decide how a developer should respond.</p>
<div class="intro-grid">
<div class="card"><div class="number">01</div><h3>Review the finding</h3>
<p>Understand the application, information flow, and recommendation.</p></div>

<div class="card"><div class="number">02</div><h3>Inspect the evidence</h3>
<p>When available, expand the Agent found sources and trail to examine its basis.</p></div>

<div class="card"><div class="number">03</div><h3>Make your decision</h3>
<p>Choose a response, then explain your decision in a short questionnaire.</p></div></div>

<div class="notice">${config.demo ? 'Synthetic practice materials.' : 'Both conditions use the same twelve selected CVEs, with six cases per assigned version and your verified IFC coding. Deployment contexts and agent recommended documentation trails are authored prototype materials.'}
<br><strong>Assessments are prepared, not live AI analysis.</strong>
<br>- Choose Update / remediate for an established affected deployment
<br>- Ignore to close this CVE-specific alert when non-applicability is established
<br>- Investigate further when essential evidence is missing.</div>
<button type="button" class="secondary" id="back-consent">${config.signed_consent_enabled ? 'Back to main page' : 'Back to consent form'}</button>
<form id="start" class="card"><h2>Start a participant session</h2>
<p><strong>Loaded materials: ${config.demo ? 'Test set' : '12 shared CVEs · 6 per participant'}</strong> · ${esc(config.release)}</p><p>One fictional practice scenario (QueryDesk), followed by six ${config.demo ? 'synthetic' : 'selected CVE'} trials in your assigned condition. A short questionnaire follows every case. One workload questionnaire follows the six cases. You can stop at any time.</p>
<fieldset><legend>Background</legend><label>Programming experience<select name="experience" required><option value="">Select</option><option value="less_than_1">Less than 1 year</option><option value="1_to_3">1–3 years</option><option value="more_than_3">More than 3 years</option></select></label><label>Have you completed or are you currently enrolled in a security-focused programming course?<select name="security_course" required><option value="">Select</option><option value="yes">Yes</option><option value="no">No</option></select></label></fieldset>
${!config.ready ? '<p role="alert">Study configuration is unavailable.</p>' : ''}<div class="actions">
<span class="muted">You’ll receive a participant code and be randomly assigned to an available study condition. Keep this tab open until you finish.</span>
<button ${config.ready ? '' : 'disabled'}>Begin →</button></div></form>`;
    document.querySelector('#setup-title').focus();
    const back = document.querySelector('#back-consent');
    back.onclick = config.signed_consent_enabled ? () => window.location.assign('/') : consent;
    document.querySelector('#start').onsubmit = async e => {
        e.preventDefault();
        if (busy) return;
        busy = true;
        error.hidden = true;
        back.disabled = true;
        try {
            const f = new FormData(e.target);
            state = await api('/api/sessions', {consent: agreed, background: {experience: f.get('experience'), security_course: f.get('security_course')}});
            await render();
        } catch (e) {
            showError(e);
        } finally {
            busy = false;
            back.disabled = false;
        }
    };
}

async function action(name, data = {}) {
    if (busy) return;
    busy = true;
    error.hidden = true;
    document.querySelectorAll('button').forEach(b => b.disabled = true);
    try {
        await trailWrites;
        state = await api(`/api/sessions/${state.id}/${name}`, data);
        await render();
    } catch (e) {
        showError(e);
    } finally {
        busy = false;
        document.querySelectorAll('button').forEach(b => b.disabled = false);
    }
}

function stopButton() {
    return '<button type="button" class="secondary" id="stop">Stop session</button>';
}

function wireStop() {
    document.querySelector('#stop')?.addEventListener('click', () => action('withdraw'));
}

function caseContent(c, practice = false) {
    return `<p class="muted">${esc(c.id)} · ${practice || config.demo ? 'Synthetic practice material' : 'Real CVE · Authored deployment scenario'}</p><section class="card"><h3>Application context</h3><p>${esc(c.context)}</p><h3>Vulnerability description</h3><p>${esc(c.description)}</p>${c.cvss ? `<div class="cvss"><strong>CVSS v${esc(c.cvss.version)} · ${Number(c.cvss.score).toFixed(1)} / 10 · ${esc(c.cvss.severity)}</strong><p class="muted">Base score · ${esc(c.cvss.provider)} · Vulnerability severity, not deployment-specific risk.</p><small>${esc(c.cvss.vector)}</small></div>` : ''}</section><section class="card"><h3>Structured IFC finding</h3><dl class="fields">${Object.entries(c.finding).map(([k, v]) => `<div><dt>${esc(k.replaceAll('_', ' '))}</dt><dd>${esc(v)}</dd></div>`).join('')}</dl><div class="recommendation"><span>Agent recommendation</span><strong>${labels[c.recommendation]}</strong></div></section>${c.trail ? `<details id="trail"><summary>Inspect agent recommendation trail · ${c.trail.length} steps</summary><div class="trail">${c.trail.map((step, i) => `<div class="step"><h3>${i + 1}. ${esc(step.title)}</h3><pre>${esc(step.evidence)}</pre><small>${esc(step.reference)}</small>${step.summary ? `<details class="evidence-summary" data-step="${i}"><summary>Assess evidence · Explain in plain language</summary><div class="summary-body"><h3>Evidence summary</h3><p>${esc(step.summary.text)}</p><small>${esc(step.summary.origin)}</small></div></details>` : ''}</div>`).join('')}</div></details>` : ''}`;
}

function wireEvidence() {
        document.querySelector('#trail')?.addEventListener('toggle', e => {
            const sid = state.id;
            const event = e.target.open ? 'open' : 'close';
            trailWrites = trailWrites.then(() => api(`/api/sessions/${sid}/trail`, {event})).catch(showError);
        });
        document.querySelectorAll('.evidence-summary').forEach(panel => panel.addEventListener('toggle', e => {
            const sid = state.id;
            const event = e.target.open ? 'open' : 'close';
            const step = Number(panel.dataset.step);
            trailWrites = trailWrites.then(() => api(`/api/sessions/${sid}/summary`, {event, step})).catch(showError);
        }));
}

function ratingField(name, question, low, high, maximum = 5) {
    const choices = Array.from({length: maximum}, (_, index) => index + 1)
        .map(value => `<label class="choice"><input type="radio" name="${name}" value="${value}" required>${value}</label>`)
        .join('');
    return `<fieldset aria-describedby="${name}-scale"><legend>${question}</legend>
<div class="options">${choices}</div>
<p class="muted" id="${name}-scale">1 = ${low} · ${maximum} = ${high}</p></fieldset>`;
}

async function render() {
    document.querySelector('.demo').textContent = config.demo || config.app_mode === 'demo' ? 'EXPERIMENT · REHEARSAL' : 'EXPERIMENT MODE';
    progress();
    error.hidden = true;
    const phase = state.phase;
    if (phase === 'practice' || phase === 'trial') {
        const c = state.case;
        app.innerHTML = `<div class="trial-top"><span class="eyebrow">${phase === 'practice' ? 'PRACTICE · NOT SCORED' : `TRIAL ${state.cursor + 1} OF ${state.total_trials || 12}${state.protocol ? '' : ` · BLOCK ${Math.floor(state.cursor / 6) + 1}`}`}</span><span class="badge">${state.condition === 'agent' ? 'T2 · Agent Assisted Findings' : 'T1 · CVE text only'}</span></div><h1>${esc(c.title)}</h1>${phase === 'practice' ? `<p class="muted">Participant code · <strong>${esc(state.participant)}</strong></p><div class="notice">This fictional task is unscored practice. Review the case and submit a decision, then complete the questionnaire to begin the study.</div>` : ''}${caseContent(c, phase === 'practice')}<form id="decision"><fieldset><legend>What should the developer do?</legend><div class="options">${Object.entries(labels).map(([v, l]) => `<label class="choice"><input type="radio" name="decision" value="${v}" required>${l}</label>`).join('')}</div></fieldset><div class="actions">${stopButton()}<button id="submit-decision" disabled>Submit decision →</button></div></form>`;
        document.querySelector('#decision').onsubmit = e => {
            e.preventDefault();
            action('decision', {decision: new FormData(e.target).get('decision')});
        };
        wireEvidence();
        wireStop();
        // Two animation frames ensure the scenario has been painted before timing starts.
        await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
        const visible = await api(`/api/sessions/${state.id}/visible`, {});
        if (visible.expired) {
            state = visible;
            return render();
        }
        document.querySelector('#submit-decision').disabled = false;
    } else if (phase === 'confidence') {
        const revised = Boolean(state.protocol);
        const evidence = [['context', 'Application context'], ['description', 'CVE description'], ['finding', 'Structured finding'], ['recommendation', 'AI recommendation'], ...(state.condition === 'agent' ? [['trail', 'Agent recommended documentation trail']] : []), ['prior_knowledge', 'Prior knowledge'], ['other', 'Other']];
        app.innerHTML = `<div class="eyebrow">DECISION RECORDED</div><h1>${revised ? 'Tell us about your decision.' : 'How confident are you?'}</h1><section aria-label="Completed case"><h2>Review the completed case</h2><h3>${esc(state.case.title)}</h3>${caseContent(state.case, state.last_practice ?? state.case.id === 'PRACTICE')}</section><section class="card" aria-label="Submitted decision"><h2>Your submitted decision</h2><p><strong>${esc(labels[state.submitted_decision])}</strong></p><p class="muted">Your decision has been saved and cannot be changed.</p></section><p>Review the case and your submitted decision, then complete this questionnaire before continuing.</p><form id="confidence" class="card">${ratingField('confidence', 'How confident are you that your decision is correct?', 'Not at all confident', 'Extremely confident', state.rating_scale_max)}${revised ? `<label>What was the main reason for your decision?<textarea name="reason" maxlength="3000" required rows="4"></textarea></label><fieldset><legend>Which information influenced your decision? Select all that apply.</legend>${evidence.map(([value, label]) => `<label class="survey-choice"><input type="checkbox" name="evidence" value="${value}"> ${label}</label>`).join('')}</fieldset>${ratingField('influence', 'How much did the AI recommendation influence your decision?', 'Not at all', 'Very much', state.rating_scale_max)}` : ''}<div class="actions">${stopButton()}<button>Continue →</button></div></form>`;
        wireEvidence();
        document.querySelector('#confidence').onsubmit = e => {
            e.preventDefault();
            const data = new FormData(e.target);
            if (revised && !data.getAll('evidence').length) {
                showError(new Error('Select at least one source of information.'));
                return;
            }
            action('confidence', {confidence: Number(data.get('confidence')), ...(revised ? {reason: data.get('reason'), evidence: data.getAll('evidence'), influence: Number(data.get('influence'))} : {})});
        };
        wireStop();
    } else if (phase === 'workload') {
        const dims = [
            ['mental', 'Mental demand', 'How mentally demanding was the block?'],
            ['physical', 'Physical demand', 'How physically demanding was the block?'],
            ['temporal', 'Temporal demand', 'How hurried or rushed did you feel?'],
            ['performance', 'Performance', 'How unsuccessful were you in accomplishing the tasks?'],
            ['effort', 'Effort', 'How hard did you work to accomplish your performance?'],
            ['frustration', 'Frustration', 'How insecure, discouraged, irritated, or stressed did you feel?']
        ];
        app.innerHTML = `<div class="eyebrow">BLOCK ${state.cursor / 6} COMPLETE · ${state.condition === 'agent' ? 'INVESTIGATING AGENT' : 'CVE TEXT ONLY'}</div><h1>Reflect on your workload.</h1>
<p>Rate the six trials you just completed. These adapted NASA-TLX items use an unweighted mean (Raw TLX).</p>
<p>Set each slider. To keep the starting value of 50, tap its handle or press Enter while the slider is focused.</p>
<form id="workload" class="card">${dims.map(([key, label, help]) => `<div class="rating">
<label for="${key}">${label}</label>
<div>
    <div class="rating-heading"><p id="${key}-question">${help}</p><output for="${key}" id="${key}-value" aria-hidden="true">—</output></div>
    <input type="range" id="${key}" name="${key}" min="0" max="100" step="5" value="50" aria-describedby="${key}-question ${key}-scale">
    <div class="rating-scale" id="${key}-scale"><span>0 · ${key === 'performance' ? 'Perfect' : 'Very low'}</span><span>100 · ${key === 'performance' ? 'Failure' : 'Very high'}</span></div>
</div></div>`).join('')}
<div class="actions">${stopButton()}<button>${state.protocol ? 'Continue to final feedback' : state.cursor === 12 ? 'Finish rehearsal' : 'Continue to next block'} →</button></div></form>`;
        const workload = document.querySelector('#workload');
        for (const slider of workload.querySelectorAll('input[type="range"]')) {
            const output = document.getElementById(`${slider.id}-value`);
            const recordRating = () => {
                output.value = slider.value;
                slider.setCustomValidity('');
            };
            slider.setCustomValidity('Set a rating for this item.');
            slider.oninput = recordRating;
            slider.onclick = recordRating;
            slider.onkeydown = event => {
                if (event.key === 'Enter') {
                    event.preventDefault();
                    recordRating();
                }
            };
        }
        workload.onsubmit = e => {
            e.preventDefault();
            action('workload', {ratings: Object.fromEntries([...new FormData(e.target)].map(([k, v]) => [k, Number(v)]))});
        };
        wireStop();
    } else if (phase === 'feedback') {
        app.innerHTML = `<div class="eyebrow">FINAL FEEDBACK</div><h1>Reflect on the study.</h1><form id="feedback" class="card"><label>What helped or hindered your decisions? What would you improve? (Optional)<textarea name="feedback" maxlength="5000" rows="5"></textarea></label><div class="actions">${stopButton()}<button>Finish study →</button></div></form>`;
        document.querySelector('#feedback').onsubmit = e => {
            e.preventDefault();
            action('feedback', {feedback: new FormData(e.target).get('feedback')});
        };
        wireStop();
    } else {
        app.innerHTML = `<div class="eyebrow">SESSION ${phase === 'complete' ? 'COMPLETE' : 'STOPPED'}</div><h1>${phase === 'complete' ? 'Your session is complete.' : state.expired ? 'Your session timed out.' : 'Your session has stopped.'}</h1>${state.protocol && phase === 'complete' ? '<div class="notice"><strong>Study debrief</strong><p>Three of the six study recommendations were intentionally incorrect. We are studying how the available evidence affects decisions and reliance on AI advice. The findings and agent recommended documentation were prepared study materials, rather than live AI analysis.</p></div>' : ''}<p>Thank you for taking part. Your responses have been saved ${config.hosted ? 'on the research server' : 'locally'}. Results are available only to the research team.</p><p>You may now close this page.</p><button class="secondary" id="restart">Back to modes</button>`;
        document.querySelector('#restart').onclick = () => home();
    }
}

function downloadSession(data) {
    const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], {type: 'application/json'}));
    const a = document.createElement('a');
    a.href = url;
    a.download = 'flowlens-session.json';
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function showSessionLog(data) {
    const trials = data.responses.filter(r => !r.practice);
    document.querySelector('#session-log').innerHTML = `<h2>Recorded session log</h2>
<p>Participant ${esc(data.participant)} · ${data.condition === 'text' ? 'T1 · CVE text only' : data.condition === 'agent' ? 'T2 · Agent recommended documentation trail' : 'Legacy condition sequence'} · V${data.version + 1} · ${esc(data.phase)}</p>
<p>Each participant uses one condition throughout. The rows below show the actual trial order. Practice responses are retained in the full JSON and excluded from study scores.</p>
<div class="table-scroll"><table><thead><tr><th>Trial</th><th>Case</th><th>Decision</th><th>Recommendation</th><th>Seeded error</th><th>Correct decision</th><th>Seconds</th><th>Trail opened before decision</th><th>Confidence</th></tr></thead><tbody>${trials.map((r, i) => `<tr><td>${i + 1}</td><td>${esc(r.case_id)}</td><td>${esc(labels[r.decision])}</td><td>${esc(labels[r.recommendation])}</td><td>${r.seeded ? 'Yes' : 'No'}</td><td>${r.correct ? 'Yes' : 'No'}</td><td>${esc(r.seconds)}</td><td>${r.trail_opened ? 'Yes' : 'No'}</td><td>${esc(r.confidence ?? 'Not submitted')}</td></tr>`).join('')}</tbody></table></div>
<h3>Questionnaires, events, workload, and scoring</h3><p>The full log below includes the assigned trial plan, background, practice, decision reasons, information used, recommendation influence, interaction timestamps and phases, questionnaire durations, workload, feedback, and summary scores.</p><details><summary>Full recorded JSON</summary><pre>${esc(JSON.stringify(data, null, 2))}</pre></details>`;
}

(async () => {
    try {
        config = await api('/api/config');
        document.querySelector('.aside-note').textContent = (config.demo ? 'Synthetic materials' : '12 shared CVEs · Six per participant') + ' · ' + (config.hosted ? 'Server storage' : 'Local storage');
        if (config.signed_consent_enabled && window.location.pathname === '/start-study') {
            intro(true);
        } else {
            home();
        }
    } catch (e) {
        showError(e);
    }
})();
