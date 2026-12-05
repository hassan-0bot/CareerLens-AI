'use strict';
const $ = id => document.getElementById(id);
const esc = x => String(x ?? 'Unknown').replace(/[&<>"']/g, c => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;'
} [c]));
const names = ['Skill investment', 'What-if simulator', 'Opportunity index', 'Career agent', 'Skill graph', 'Evaluation', 'Candidate profile'];
const icons = ['⌁', '⇄', '▤', '◌', '⑂', '▥', '◎'];
let state, screen = 0,
    results = [],
    lastPlan = [],
    profileDraft, noticeTimer, lastFilters = {},
    lastTargets = null,
    version = 0;

function notice(s) {
    $('notice').textContent = s;
    clearTimeout(noticeTimer);
    noticeTimer = setTimeout(() => $('notice').textContent = '', 6500)
}
async function api(path, data, method) {
    const res = await fetch('/api/' + path, {
        method: method || (data ? 'POST' : 'GET'),
        headers: data ? {
            'Content-Type': 'application/json'
        } : {},
        body: data ? JSON.stringify(data) : undefined
    });
    const obj = await res.json();
    if (!res.ok) throw Error(typeof obj.detail === 'string' ? obj.detail : JSON.stringify(obj.detail));
    return obj
}
const opts = (items, start = 'Any') => '<option value="">' + esc(start) + '</option>' + items.map(x => '<option>' + esc(x) + '</option>').join('');
const field = (label, control) => '<label class="field">' + label + control + '</label>';
const select = (id, items, start) => '<select id="' + id + '">' + opts(items, start) + '</select>';
const number = (id, value, max) => '<input type="number" id="' + id + '" value="' + value + '" min="0" max="' + max + '">';
const input = (id, value = '', placeholder = '') => '<input id="' + id + '" value="' + esc(value) + '" placeholder="' + esc(placeholder) + '">';
const chips = a => '<div class="chips">' + a.map(s => '<span class="chip">' + esc(s) + '</span>').join('') + '</div>';
const checked = id => Array.from($(id).querySelectorAll('input:checked'), n => n.value);
const checks = (id, items, on = []) => '<div class="checks" id="' + id + '">' + items.map(s => '<label><input type="checkbox" value="' + esc(s) + '" ' + (on.includes(s) ? 'checked' : '') + '> ' + esc(s) + '</label>').join('') + '</div>';
const title = (name, desc) => '<div class="eyebrow">Opportunity studio &nbsp;/&nbsp; ' + esc(state.date) + '</div><h1>' + name + '</h1><p class="intro">' + desc + '</p>';
const table = (heads, rows) => '<div class="scroll"><table><thead><tr>' + heads.map(h => '<th>' + h + '</th>').join('') + '</tr></thead><tbody>' + rows.map(r => '<tr>' + r.map(x => '<td>' + x + '</td>').join('') + '</tr>').join('') + '</tbody></table></div>';
const cash = x => x == null ? 'Unknown' : '₹' + Number(x).toLocaleString('en-IN');
const cities = ['Bengaluru', 'Gurugram', 'Pune', 'Chennai'],
    modes = ['Remote', 'Hybrid', 'On-site'];

function filterUI(p, full = false) {
    return '<div class="two">' + field('Work mode', select(p + 'mode', modes)) + field('Location', select(p + 'loc', cities)) + '</div>' + field('Minimum monthly pay (₹)', number(p + 'sal', '', '200000')) + (full ? field('Role type', select(p + 'kind', ['Internship', 'Full-time'])) + field('Maximum required experience (years)', number(p + 'exp', '', 65)) + field('Mandatory skill', select(p + 'skill', Object.keys(state.skills))) : '')
}

function filters(p) {
    let f = {
        location: $(p + 'loc').value,
        mode: $(p + 'mode').value || null,
        salary: $(p + 'sal').value === '' ? null : Number($(p + 'sal').value)
    };
    if ($(p + 'kind')) Object.assign(f, {
        kind: $(p + 'kind').value || null,
        required_skill: $(p + 'skill').value || null,
        max_experience: $(p + 'exp').value === '' ? null : Number($(p + 'exp').value)
    });
    return f
}
async function view(n) {
    screen = n;
    version++;
    $('crumb').textContent = names[n];
    $('nav').innerHTML = names.map((x, i) => '<button data-nav="' + i + '" class="' + (i === n ? 'on' : '') + '"><span>' + icons[i] + '</span>' + x + '</button>').join('');
    await [investment, simulator, indexView, agent, graph, evaluation, profile][n]()
}
const content = html => $('content').innerHTML = html;
async function investment() {
    content(title('Skill investment optimiser', 'Choose a learning budget. Compare the skill portfolios it can buy across your target opportunities.') + '<div class="grid"><div class="stack"><div class="card"><h2>Planning constraints</h2><div class="two">' + field('Learning hours', number('hours', 40, 500)) + field('Budget (₹)', number('cost', 1000, 100000)) + '</div>' + field('Double the weight of a field', select('focus', state.tracks, 'All fields equally')) + '<details><summary>Target restrictions</summary>' + filterUI('o') + field('Target job IDs (optional)', input('targets', '', 'CL-010, CL-022')) + '</details><button class="primary wide" id="solve">Optimise investment →</button></div><div class="card"><div class="paneltop"><h2>Starting skills</h2></div>' + chips(state.profile.skills) + '<p class="note muted">Learning time and cost are editable catalogue estimates. Skill eligibility covers mandatory requirements.</p></div></div><div id="plan" class="stack">Solving…</div></div><div id="alg"></div>');
    $('solve').onclick = solve;
    await solve()
}
async function solve() {
    const v = version;
    $('solve').disabled = true;
    try {
        const ids = $('targets').value.trim();
        const r = await api('optimise', {
            hours: +$('hours').value,
            cost: +$('cost').value,
            focus: $('focus').value,
            filters: filters('o'),
            target_ids: ids ? ids.split(',').map(x => x.trim().toUpperCase()) : null
        });
        if (v !== version) return;
        const a = r.algorithms.exact;
        lastPlan = a.plan;
        lastFilters = filters('o');
        lastTargets = ids ? ids.split(',').map(x => x.trim().toUpperCase()) : null;
        $('plan').innerHTML = '<div class="hero"><div class="eyebrow">Exact solution · SciPy MILP</div><span class="big">' + a.objective + '</span><h2>weighted coverage points</h2><div class="statline"><span><b>+' + (a.objective - r.baseline).toFixed(1) + '</b> vs. baseline</span><span><b>' + a.unlocked.length + '</b> newly eligible</span><span><b>' + r.jobs + '</b> targets</span></div></div><div class="card"><div class="paneltop"><h2>Learning sequence</h2><span class="tag">' + a.hours + ' h · ' + cash(a.cost) + '</span></div><ol class="steps">' + a.plan.map((s, i) => '<li><em>' + (i + 1) + '</em><b>' + esc(s) + '</b><small>' + state.skills[s].hours + ' h · ' + cash(state.skills[s].cost) + '</small></li>').join('') + '</ol>' + (!a.plan ? 'No additional skills needed or affordable.' : '') + '<button id="tryPlan">Simulate these skills →</button></div>';
        $('tryPlan').onclick = () => view(1);
        $('alg').innerHTML = '<div class="results"><h2>Solver comparison</h2>' + table(['Algorithm', 'Coverage', 'Budget used', 'Runtime', 'Feasible'], Object.entries(r.algorithms).map(([k, x]) => [esc(k), x.objective, x.hours + ' h · ' + cash(x.cost), x.runtime_ms.toFixed(2) + ' ms', 'Yes'])) + '<p class="note muted">Timings are measured on this run. Enumeration is capped at 14 unknown skills. Coverage points express catalogue priorities, not hiring odds.</p></div>'
    } finally {
        if (v === version) $('solve').disabled = false
    }
}
async function simulator() {
    content(title('Career what-if simulator', 'Change one assumption, then compare ranks and mandatory skill gaps against the same market snapshot.') + '<div class="pair"><div class="card"><h2>Current scenario</h2>' + chips(state.profile.skills) + filterUI('b') + '</div><div class="card"><h2>Proposed scenario</h2>' + checks('added', Object.keys(state.skills).filter(x => !state.profile.skills.includes(x)), lastPlan) + filterUI('a') + '</div></div><button class="primary wide" id="simulate">Compare scenarios →</button><div id="delta"></div>');
    for (const prefix of ['a', 'b']) {
        $(prefix + 'mode').value = lastFilters.mode || '';
        $(prefix + 'loc').value = lastFilters.location || '';
        $(prefix + 'sal').value = lastFilters.salary ?? ''
    }
    $('simulate').onclick = async () => {
        const r = await api('simulate', {
            before: filters('b'),
            after: filters('a'),
            added: checked('added'),
            target_ids: lastTargets
        });
        if (!$('delta')) return;
        const rows = r.changes.slice().sort((a, b) => b.gain - a.gain);
        $('delta').innerHTML = '<div class="results"><h2>' + r.before + ' → ' + r.after + ' skill-eligible opportunities</h2>' + table(['Opportunity', 'Before', 'After', 'Change', 'Remaining mandatory gaps'], rows.map(j => [esc(j.id + ' · ' + j.title), j.before ?? '—', j.after ?? '—', j.gain ? 'Newly eligible' : j.lost ? 'Lost eligibility' : j.movement === null ? 'Scope changed' : j.movement > 0 ? '↑ ' + j.movement : j.movement < 0 ? '↓ ' + (-j.movement) : '—', j.missing === null ? 'Outside scope' : esc(j.missing.join(', ') || 'None')])) + '</div>'
    };
    await $('simulate').onclick()
}
async function indexView() {
    content(title('Opportunity index', 'Search the synthetic catalogue and inspect the evidence behind each recommendation.') + '<div class="grid"><div class="card"><h2>Search & filters</h2>' + field('Search', input('q', '', 'e.g. airflow and cooling')) + field('Retrieval method', select('method', ['hybrid', 'semantic', 'keyword'], 'Default · hybrid')) + filterUI('j', true) + '<button class="primary wide" id="search">Find opportunities</button></div><div id="jobs" class="card"></div></div>');
    $('search').onclick = async () => {
        results = await api('search', {
            ...filters('j'),
            query: $('q').value,
            method: $('method').value || 'hybrid'
        });
        if ($('jobs')) renderJobs(12)
    };
    await $('search').onclick()
}

function renderJobs(count) {
    $('jobs').innerHTML = '<h2>' + results.length + ' opportunities</h2>' + results.slice(0, count).map(j => '<div class="row"><div class="meta">' + esc(j.id + ' / ' + j.company) + '</div><strong>' + esc(j.title) + '</strong><small>' + esc(j.location + ' · ' + j.mode) + ' · ' + cash(j.salary) + ' / month</small><details><summary>Score ' + (100 * j.score).toFixed(1) + ' / 100 · ' + (j.eligible ? 'skill-eligible' : j.missing.length + ' mandatory gaps') + '</summary>' + table(['Component', 'Value'], Object.entries(j.parts).map(([k, v]) => [k, (v * 100).toFixed(1) + '%'])) + '<p>Matched: ' + esc(j.matched.join(', ') || 'None') + '<br>Mandatory gaps: ' + esc(j.missing.join(', ') || 'None') + '<br>Preferred gaps: ' + esc(j.preferred_missing.join(', ') || 'None') + '</p></details><button data-save="' + j.id + '">Save job</button> <button data-rate="' + j.id + '">Mark useful</button></div>').join('') + (count < results.length ? '<button id="more">Show more</button>' : '');
    if ($('more')) $('more').onclick = () => renderJobs(count + 20)
}

function agent() {
    content(title('Career agent', 'Search, refine, compare or shortlist verified records. Follow-up filters are stored in this browser session.') + '<div class="card">' + field('Agent mode', select('agentMode', ['offline', 'ollama'], 'Offline commands')) + field('Message', input('message', '', 'Find remote Python internships')) + '<div class="toolbar"><button class="primary" id="ask">Send</button>' + ['Compare the first two', 'Only show ones above ₹30,000', 'Show saved jobs'].map(x => '<button data-prompt="' + esc(x) + '">' + esc(x) + '</button>').join('') + '</div><div id="transcript"></div></div>');
    $('ask').onclick = async () => {
        let m = $('message').value;
        const r = await api('chat', {
            message: m,
            mode: $('agentMode').value || 'offline'
        });
        if (!$('transcript')) return;
        let items = r.result.jobs || r.result;
        let display = Array.isArray(items) ? table(['ID', 'Role', 'Location / mode', 'Pay / month', 'Experience', 'Mandatory gaps'], items.map(j => [esc(j.id), esc(j.title + ' · ' + j.company), esc(j.location + ' · ' + j.mode), cash(j.salary), j.experience == null ? 'Unknown' : esc(j.experience) + ' yr', esc(j.missing.join(', ') || 'None')])) : '<pre>' + esc(JSON.stringify(items, null, 2)) + '</pre>';
        $('transcript').insertAdjacentHTML('afterbegin', '<div class="row"><b>' + esc(m) + '</b><div class="meta">' + esc(r.mode + ' / ' + r.tool) + '</div>' + (r.evidence ? '<p><b>' + esc(r.evidence.id) + '</b> · ' + esc(r.evidence.field) + ': ' + esc(r.evidence.value) + '</p>' : '') + display + '<details><summary>Tool arguments</summary><pre>' + esc(JSON.stringify(r.arguments, null, 2)) + '</pre></details></div>')
    }
}

function graph() {
    let pos = {};
    state.graph.forEach((level, l) => level.forEach((s, i) => pos[s] = [100 + l * 245, 45 + i * 55]));
    let height = 60 + 55 * Math.max(...state.graph.map(x => x.length));
    let edges = '',
        nodes = '';
    for (const [s, [x, y]] of Object.entries(pos)) {
        for (const p of state.skills[s].requires) {
            let [u, v] = pos[p];
            edges += '<path d="M ' + (u + 78) + ' ' + v + ' C ' + (u + 126) + ' ' + v + ' ' + (x - 125) + ' ' + y + ' ' + (x - 82) + ' ' + y + '" stroke="#81997c" fill="none" marker-end="url(#arr)"/>'
        }
        nodes += '<rect x="' + (x - 79) + '" y="' + (y - 16) + '" width="158" height="32" rx="7" fill="' + (state.profile.skills.includes(s) ? '#d4edac' : '#f2f4ec') + '"/><text x="' + x + '" y="' + (y + 5) + '" text-anchor="middle" font-size="13">' + esc(s) + '</text>'
    }
    content(title('Skill dependency graph', 'Follow arrows from prerequisite to dependent skill. Green nodes are already in your profile.') + '<div class="card scroll"><svg class="graph" role="img" aria-label="Curated skill prerequisites" viewBox="0 0 ' + (state.graph.length * 245 - 40) + ' ' + height + '"><defs><marker id="arr" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><path d="M0,0 L8,3 L0,6" fill="#81997c"/></marker></defs>' + edges + nodes + '</svg><p class="note">Edges represent the curated learning pathway in data/skills.json. Other learning sequences are possible.</p></div>')
}
async function evaluation() {
    content(title('Evaluation ledger', 'Measured retrieval quality, solver benchmarks and reliability checks from the bundled evaluation run.') + '<div id="eval">Loading measurements…</div>');
    const r = await api('evaluation');
    if (!$('eval')) return;
    $('eval').innerHTML = '<div class="card"><h2>Retrieval benchmark</h2>' + table(['Method', 'Precision@5', 'Recall@5', 'MRR', 'nDCG@5', 'Mean ms'], Object.entries(r.retrieval).map(([k, v]) => [k, ...['precision','recall','mrr','ndcg','mean_ms'].map(metric => v[metric].toFixed(3))])) + Object.entries(r.retrieval).map(([k, v]) => '<p>' + k + ' · nDCG@5 ' + v.ndcg.toFixed(3) + '</p><div class="chart"><i style="width:' + 100 * v.ndcg + '%"></i></div>').join('') + '</div><div class="results"><h2>Reliability checks</h2>' + table(['Case', 'Outcome', 'Observation'], r.cases.map(c => [esc(c.name), esc(c.status), esc(c.detail)])) + '</div><div class="results"><h2>Solver scaling</h2>' + table(['Unknown skills', 'Targets', 'Algorithm', 'Objective', 'ms', 'Feasible'], r.scaling.map(x => [x.n, x.jobs, x.method, x.objective, x.runtime_ms.toFixed(2), x.feasible ? 'Yes' : 'No'])) + '</div><div class="results"><h2>Market replay</h2><p>First four results before: ' + esc(r.market.before.join(', ')) + '<br>After: ' + esc(r.market.after.join(', ')) + '</p>' + table(['Event', 'ID', 'Vector recomputed'], r.market.events.map(e => [esc(e.status), esc(e.id), e.embedded ? 'Yes' : 'No'])) + '</div><div class="results"><h2>Agent evidence</h2><p>' + r.offline_commands.trials + ' offline commands · ' + (100 * r.offline_commands.tool_accuracy).toFixed(0) + '% tool selection · ' + (100 * r.offline_commands.argument_accuracy).toFixed(0) + '% argument agreement. Live Ollama quality is unmeasured.</p><p>Observed failure: keyword search ranked Business Analytics first for “investigate airflow around a wing”. Both hybrid and concept search ranked Thermal Flow first in the seed benchmark.</p></div>'
}

function profile() {
    profileDraft = structuredClone(state.profile);
    drawProfile()
}

function drawProfile() {
    let p = profileDraft;
    content(title('Candidate profile', 'Review the skills and preferences used by the ranking and planning engines.') + '<div class="pair"><div class="card"><h2>Candidate details</h2>' + checks('skills', Object.keys(state.skills), p.skills) + field('Education', input('edu', p.education)) + field('Projects', input('projects', p.projects)) + field('Experience (years)', number('years', p.experience ?? '', 65)) + field('Area of interest', input('interest', p.interest)) + field('Preferred work mode', select('pref', modes, 'No preference')) + '<button id="apply" class="primary">Save profile</button></div><div class="card"><h2>Review a résumé</h2>' + field('Text PDF · up to 2 MB', '<input type="file" id="pdf" accept="application/pdf">') + field('Extraction', select('extractMode', ['offline', 'ollama'], 'Offline vocabulary')) + '<button id="readPdf">Extract for review</button><p class="note muted">The document is processed in memory. Review extracted fields before saving. Ollama requires a running local model.</p></div></div>');
    $('pref').value = p.preferred_mode || '';
    $('apply').onclick = async () => {
        state.profile = await api('profile', {
            skills: checked('skills'),
            education: $('edu').value,
            projects: $('projects').value,
            experience: $('years').value === '' ? null : +$('years').value,
            interest: $('interest').value,
            preferred_mode: $('pref').value || null
        }, 'PUT');
        lastPlan = [];
        lastTargets = null;
        lastFilters = {};
        notice('Profile saved. Planning now uses your changes.')
    };
    $('readPdf').onclick = async () => {
        let file = $('pdf').files[0];
        if (!file) throw Error('Choose a PDF first.');
        let fd = new FormData();
        fd.append('file', file);
        let res = await fetch('/api/resume?mode=' + ($('extractMode').value || 'offline'), {
            method: 'POST',
            body: fd
        });
        let data = await res.json();
        if (!res.ok) throw Error(data.detail);
        profileDraft = data;
        drawProfile();
        notice('Draft extracted. Review and save your profile.')
    }
}
document.addEventListener('click', async e => {
    let b = e.target.closest('button');
    if (!b) return;
    if (b.dataset.nav !== undefined) await view(+b.dataset.nav);
    if (b.dataset.rate) {
        await api('feedback',{id:b.dataset.rate,useful:true},'PUT');notice('Feedback recorded.');
    }
    if (b.dataset.save) {
        await api('chat', {
            message: 'save ' + b.dataset.save,
            mode: 'offline'
        });
        notice('Job saved to your shortlist.')
    }
    if (b.dataset.prompt) {
        $('message').value = b.dataset.prompt;
        await $('ask').onclick()
    }
});
window.addEventListener('unhandledrejection', e => {
    notice(e.reason.message || String(e.reason));
    e.preventDefault()
});
$('profileLink').onclick = () => view(6);
(async () => {
    state = await api('workspace');
    await view(0)
})()
