function ci(v, c) {
  return v.toFixed(2) + ' <span class="muted">[' + c[0].toFixed(2) + '-' + c[1].toFixed(2) + ']</span>';
}

function renderResults(d) {
  let h = '<p class="muted">' + esc(d.meta.note) + ' Intervals are ' + esc(d.meta.ci) + ' (' + d.meta.bootstrap_resamples + ' resamples).</p>';
  d.sets.forEach((s) => {
    h += '<h3>' + esc(s.name) + ' <span class="muted">(' + s.n + ' items, ' + s.bad + ' bad)</span></h3><table><tr><th>Model</th><th>TP</th><th>FP</th><th>TN</th><th>FN</th><th>Precision</th><th>Recall</th><th>F1</th></tr>';
    s.models.forEach((m) => {
      h += '<tr><td>' + esc(m.model) + '</td><td>' + m.tp + '</td><td>' + m.fp + '</td><td>' + m.tn + '</td><td>' + m.fn + '</td><td>' +
        ci(m.precision, m.precision_ci) + '</td><td>' + ci(m.recall, m.recall_ci) + '</td><td>' + ci(m.f1, m.f1_ci) + '</td></tr>';
    });
    h += '</table>';
  });
  $('#testingOut').innerHTML = h;
}

async function runTests() {
  $('#testingOut').innerHTML = '<p class="muted">Running every test set with bootstrap intervals (about half a minute)...</p>';
  try { renderResults(await api('/api/run-tests', {})); } catch (e) { $('#testingOut').innerHTML = '<p class="error">' + esc(e.message) + '</p>'; }
}

async function loadSavedResults() {
  try {
    const d = await api('/api/results');
    if (d.sets && d.sets.length) renderResults(d);
  } catch (e) { /* nothing saved yet */ }
}

document.addEventListener('DOMContentLoaded', () => {
  $('#testBtn').addEventListener('click', runTests);
});
