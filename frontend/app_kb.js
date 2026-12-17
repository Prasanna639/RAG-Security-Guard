async function loadDocs() {
  const list = $('#kbList');
  try {
    const docs = await api('/api/documents');
    list.innerHTML = docs.map((d) =>
      '<div class="card"><div class="row"><b>' + esc(d.id) + '</b><span><span class="badge ' + d.source + '">' + d.source + '</span> ' +
      (d.source === 'added' ? '<button class="ghost" data-del="' + esc(d.id) + '">Remove</button>' : '') + '</span></div>' +
      '<p class="muted">' + esc(d.preview) + '</p></div>').join('');
    list.querySelectorAll('[data-del]').forEach((b) => b.addEventListener('click', () => delDoc(b.dataset.del)));
  } catch (e) {
    list.innerHTML = '<p class="error">' + esc(e.message) + '</p>';
  }
}

async function addDoc() {
  try {
    await api('/api/documents', { text: $('#docText').value });
    $('#docText').value = '';
    $('#kbMsg').textContent = 'Document added.';
    loadDocs();
    health();
  } catch (e) {
    $('#kbMsg').textContent = e.message;
  }
}

async function delDoc(id) {
  try {
    await api('/api/documents/delete', { id: id });
    loadDocs();
    health();
  } catch (e) {
    $('#kbMsg').textContent = e.message;
  }
}

async function resetDocs() {
  await api('/api/reset', {});
  $('#kbMsg').textContent = 'Added documents removed.';
  loadDocs();
  health();
}

async function loadResults() {
  const out = $('#resultsOut');
  try {
    const d = await (await fetch('/results.json')).json();
    let h = '<p class="muted">' + esc(d.note) + '</p><h3>Rules versus learned classifier (recall)</h3>';
    d.sets.forEach((s) => {
      h += '<p><b>' + esc(s.name) + '</b></p>' + bar('Rules only', s.rules_recall, 'warn') + bar('Classifier', s.clf_recall, '');
    });
    h += '<h3>Version 3 versus Version 4</h3><table><tr><th>Test set</th><th>V3 recall</th><th>V4 recall</th><th>V3 precision</th><th>V4 precision</th></tr>';
    d.versions.forEach((v) => {
      h += '<tr><td>' + esc(v.name) + '</td><td>' + v.v3_recall.toFixed(2) + '</td><td>' + v.v4_recall.toFixed(2) +
        '</td><td>' + v.v3_precision.toFixed(2) + '</td><td>' + v.v4_precision.toFixed(2) + '</td></tr>';
    });
    out.innerHTML = h + '</table>';
  } catch (e) {
    out.innerHTML = '<p class="error">Could not load results.json</p>';
  }
}

document.addEventListener('DOMContentLoaded', () => {
  $('#addBtn').addEventListener('click', addDoc);
  $('#resetBtn').addEventListener('click', resetDocs);
});
