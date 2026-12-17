const $ = (s) => document.querySelector(s);

function esc(s) {
  const d = document.createElement('div');
  d.textContent = s;
  return d.innerHTML;
}

async function api(path, body) {
  const opt = body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) };
  const r = await fetch(path, opt);
  const data = await r.json();
  if (!r.ok) throw new Error(data.error || 'Request failed');
  return data;
}

function bar(label, v, cls) {
  const pct = Math.max(0, Math.min(100, Math.round(v * 100)));
  return '<div class="bar"><span>' + label + '</span><div class="track"><i class="' + (cls || '') + '" style="width:' + pct + '%"></i></div><b>' + pct + '%</b></div>';
}

function showTab(name) {
  document.querySelectorAll('.tab').forEach((t) => t.classList.toggle('active', t.dataset.tab === name));
  document.querySelectorAll('section.panel').forEach((p) => p.classList.toggle('active', p.id === name));
  if (name === 'kb') loadDocs();
  if (name === 'results') loadResults();
}

async function health() {
  const s = $('#status');
  try {
    const h = await api('/api/health');
    s.textContent = 'Backend online | ' + h.documents + ' documents' + (h.added ? ' (' + h.added + ' added)' : '');
    s.className = 'pill ok';
  } catch (e) {
    s.textContent = 'Backend offline';
    s.className = 'pill bad';
  }
}

document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.tab').forEach((t) => t.addEventListener('click', () => showTab(t.dataset.tab)));
  health();
  showTab('ask');
});
