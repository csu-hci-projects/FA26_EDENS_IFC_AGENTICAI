const root = document.querySelector('#research');
const error = document.querySelector('#error');
const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;'
}[c]));
const unpairedLabel = c => !c.annotations.pi ? 'No matching PI record in imported files' : 'No matching Reese record in imported files';
const display = value => value === null || value === undefined ? '<em>Missing</em>' : esc(value);
const pct = value => value === null ? 'Not defined' : `${(100 * value).toFixed(1)}%`;
let library;
let search = '';
let filter = 'paired';
let selected;
const names = {
    language: 'Language',
    domain: 'Domain',
    security_violation: 'Security violation',
    flow_type: 'Flow type',
    information_source: 'Information source',
    information_sink: 'Information sink',
    vulnerability_class: 'Vulnerability class',
    ifc_relevant: 'IFC relevance'
};
document.querySelector('#unlock').onsubmit = async event => {
    event.preventDefault();
    const input = document.querySelector('#key');
    const key = input.value.trim();
    input.value = '';
    try {
        const response = await fetch('/api/research', {headers: {Authorization: `Bearer ${key}`}});
        const data = await response.json();
        if (!response.ok) throw new Error(data.error);
        library = data;
        error.hidden = true;
        render();
    } catch (e) {
        error.hidden = false;
        error.textContent = e.message;
    }
};

function render() {
    const s = library.summary;
    root.innerHTML = `<div class="trial-top"><span class="eyebrow">RESEARCHER WORKSPACE · READ ONLY</span><button class="secondary" id="lock">Lock review</button></div><h1>Your annotations, side by side.</h1><p>Reese ratings compared with Project corrected classification ground truth, aligned by CVE ID. Original PI ratings remain available for provenance.</p><div class="intro-grid"><div class="card"><div class="number">${s.matched_cves}</div><h3>Ground-truth CVEs</h3><p>Unique CVEs coded by Reese and PI</p></div><div class="card"><div class="number">${s.disagreements}</div><h3>CVEs with differing labels</h3><p>Within the paired ground-truth set</p></div><div class="card"><div class="number">${s.duplicate_rows}</div><h3>Repeated annotations</h3><p>Provenance retained; counted once per CVE and annotator.</p></div></div><section class="card"><h2>Agreement by field</h2><p>Reese versus Project corrected on unique reference-paired CVEs. Unweighted nominal Cohen’s κ; blanks excluded. “Unknown” and “Unclear” remain categories.</p><div class="table-scroll"><table><thead><tr><th>Field</th><th>Pairs</th><th>Exact agreement</th><th>Cohen’s κ</th></tr></thead><tbody>${library.fields.map(f => {
        const m = library.agreement[f];
        return `<tr><th scope="row">${names[f]}</th><td>${m.n}</td><td>${m.agreements}/${m.n} (${pct(m.observed)})</td><td>${m.kappa === null ? esc(m.undefined_reason) : m.kappa.toFixed(3)}</td></tr>`;
    }).join('')}</tbody></table></div><p class="muted">No pooled score. ${s.conflicting_cves} CVEs have conflicting duplicate ratings. This measures agreement with the finalized reference. Original Reese–PI agreement is retained separately.</p></section><details><summary>Source coverage and import details</summary><div class="trail"><p>${s.unique_cves} unique CVEs across all imported source workbooks; ${s.matched_cves} belong to the paired ground-truth set. ${s.reese_only} Reese-only · ${s.pi_only} PI-only.</p>${library.sources.map(source => `<h3>${source.annotator === 'pi' ? 'PI' : 'Reese'} · ${esc(source.filename)}</h3><p>${source.sheets.map(s => `${esc(s.name)}: ${s.records} rows`).join(' · ')}</p><p class="muted">${source.warnings.length} import warnings · SHA-256 ${esc(source.sha256)}</p>${source.warnings.map(w => `<p>${esc(w)}</p>`).join('')}`).join('')}<p>${esc(library.method)}</p></div></details>${library.classification_reference ? `<details><summary>Shared codebook definitions</summary><p>${esc(library.classification_reference.rule)}</p>${library.classification_reference.codebook.map(item => `<p><strong>${esc(item.category)} · ${esc(item.code)}</strong><br>${esc(item.description)}</p>`).join('')}</details>` : ''}<div class="notice">The ground-truth set contains the ${s.matched_cves} unique CVEs coded by both Reese and PI (Reese set 2 and the PI main Cases sheet). Only Reese set 2 and the PI workbook with R20 in its title are included. The Random 20 exercise is a separate coding calibration test and is excluded from this project. The default view shows paired records used for agreement calculations. All 12 selected trial CVEs have both annotations.</div><div class="row library-controls"><label>Find a CVE or project<input id="search" type="text" placeholder="CVE-2025-3347 or project name"></label><label>Show<select id="filter"><option value="paired">Paired CVEs (Reese + PI)</option><option value="all">All imported CVEs</option><option value="needs_review">Differing labels / needs review</option><option value="labels_agree">Matching labels</option><option value="unpaired">Unpaired CVEs</option></select></label></div><p id="count" class="muted" aria-live="polite"></p><div class="library-grid"><div id="case-list" class="case-list" aria-label="CVE records"></div><section id="detail" class="card"></section></div>`;
    document.querySelector('#filter').value = filter;
    document.querySelector('#search').value = search;
    document.querySelector('#lock').onclick = () => {
        library = null;
        location.reload();
    };
    document.querySelector('#search').oninput = e => {
        search = e.target.value;
        list();
    };
    document.querySelector('#filter').onchange = e => {
        filter = e.target.value;
        list();
    };
    list();
}

function list() {
    const query = search.trim().toLowerCase();
    const cases = library.cases.filter(c => (filter === 'all' || (filter === 'paired' && c.matched) || c.status === filter) && `${c.cve_id} ${c.project}`.toLowerCase().includes(query));
    document.querySelector('#count').textContent = `${cases.length} CVEs shown`;
    if (!cases.some(c => c.cve_id === selected)) selected = cases[0]?.cve_id;
    document.querySelector('#case-list').innerHTML = cases.map(c => `<button class="case-button ${selected === c.cve_id ? 'selected' : ''}" data-cve="${esc(c.cve_id)}"><strong>${esc(c.cve_id)}</strong><span>${esc(c.project)}</span><small>${c.status === 'unpaired' ? unpairedLabel(c) : c.status === 'labels_agree' ? 'All field labels match' : `${c.differences.length} differing fields`}</small></button>`).join('');
    document.querySelectorAll('[data-cve]').forEach(b => b.onclick = () => {
        selected = b.dataset.cve;
        list();
    });
    detail(library.cases.find(c => c.cve_id === selected));
}

function detail(c) {
    const panel = document.querySelector('#detail');
    if (!c) {
        panel.innerHTML = '<p>No matching records.</p>';
        return;
    }
    panel.innerHTML = `<span class="eyebrow">${esc(c.severity)} · ANNOTATION RECORD</span><h2>${esc(c.cve_id)}</h2><h3>${esc(c.project)}</h3><p>${esc(c.description)}</p><div class="table-scroll"><table><thead><tr><th>Field</th><th>Reese</th><th>PI main Cases</th><th>Project corrected</th></tr></thead><tbody>${library.fields.map(f => `<tr class="${c.differences.includes(f) ? 'diff' : ''}"><th scope="row">${names[f]}${c.differences.includes(f) ? '<small>Different</small>' : ''}</th><td>${c.annotations.reese ? display(c.annotations.reese[f]) : '<em>No matching record</em>'}</td><td>${c.annotations.pi ? display(c.annotations.pi[f]) : '<em>No matching record</em>'}</td><td>${c.project_classification ? display(c.project_classification[f]) : '<em>No project classification</em>'}</td></tr>`).join('')}</tbody></table></div>${c.project_corrections?.length ? `<p>${c.project_corrections.length} documented correction occurrences. Project values use PI main Cases plus the changes document. Agreement above compares Reese with Project corrected.</p>` : ''}${c.project_prior_notes ? `<h3>Retained prior revised notes</h3><p class="annotation-notes">${esc(c.project_prior_notes.text)}</p><p class="muted">Earlier import ${esc(c.project_prior_notes.source_id)}. Not verified against the supplied workbook.</p>` : ''}${Object.entries(c.observations).map(([who, rows]) => `<h3 class="notes-heading">${who === 'pi' ? 'PI' : 'Reese'} notes and provenance</h3>${rows.map(r => {
        const source = library.sources.find(s => s.id === r.source_id);
        return `<p class="muted">${esc(source.filename)}<br>${esc(r.sheet)} · row ${r.row}</p><p class="annotation-notes">${esc(r.raw.notes || 'No notes recorded.')}</p>`;
    }).join('')}`).join('')}<p class="muted">Project corrected supplies the classification ground truth for the twelve participant cases. Deployment response rubrics are stored separately.</p>`;
}
