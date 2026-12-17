const _origShowTab = showTab;
showTab = function (name) {
  _origShowTab(name);
  if (name === 'datasets') loadDatasets();
  if (name === 'testing') loadSavedResults();
};

async function loadDatasets() {
  const out = $('#datasetsOut');
  try {
    const d = await api('/api/datasets');
    if (!d.built) { out.innerHTML = '<p class="muted">' + esc(d.message) + '</p>'; return; }
    let h = '<p class="muted">' + esc(d.split_protocol) + '</p><table><tr><th>File</th><th>Role</th><th>Items</th><th>Bad</th><th>Source</th><th>Independence</th><th>Overlap</th></tr>';
    d.files.forEach((x) => {
      h += '<tr><td>' + esc(x.file) + '</td><td>' + esc(x.role) + '</td><td>' + x.n + '</td><td>' + x.bad + '</td><td>' +
        esc(x.source) + '</td><td>' + esc(x.independence) + '</td><td>' + x.overlap_with_train_val + '</td></tr>';
    });
    out.innerHTML = h + '</table><h3>Data card</h3><pre class="cardtext">' + esc(d.card) + '</pre>';
  } catch (e) {
    out.innerHTML = '<p class="error">' + esc(e.message) + '</p>';
  }
}

async function buildDatasets() {
  $('#datasetsOut').innerHTML = '<p class="muted">Building datasets...</p>';
  try { await api('/api/build-datasets', {}); } catch (e) { $('#datasetsOut').innerHTML = '<p class="error">' + esc(e.message) + '</p>'; return; }
  loadDatasets();
}

async function runTraining() {
  const out = $('#trainingOut');
  out.innerHTML = '<p class="muted">Training and searching settings on the validation set...</p>';
  try {
    const r = await api('/api/train', {});
    const b = r.best;
    let h = '<p>Training items: <b>' + r.train_items + '</b> (' + r.train_bad + ' bad). Validation items: <b>' + r.val_items + '</b> (' + r.val_bad + ' bad).</p>' +
      '<p>5-fold cross-validation F1 on the training split: <b>' + r.cross_validation.f1_mean + ' +/- ' + r.cross_validation.f1_std + '</b></p>' +
      '<div class="verdict ok">Best on validation: alpha ' + b.alpha + ', threshold ' + b.threshold + ' (precision ' + b.precision + ', recall ' + b.recall + ', F1 ' + b.f1 + ')</div>' +
      '<h3>Validation by source</h3><table><tr><th>Part</th><th>Items</th><th>Precision</th><th>Recall</th><th>F1</th></tr>';
    Object.keys(r.validation_by_source).forEach((k) => {
      const v = r.validation_by_source[k];
      h += '<tr><td>' + esc(k) + '</td><td>' + v.n + '</td><td>' + v.precision + '</td><td>' + v.recall + '</td><td>' + v.f1 + '</td></tr>';
    });
    h += '</table><h3>Top settings tried</h3><table><tr><th>Alpha</th><th>Threshold</th><th>Precision</th><th>Recall</th><th>F1</th></tr>';
    r.grid_top.forEach((g) => { h += '<tr><td>' + g.alpha + '</td><td>' + g.threshold + '</td><td>' + g.precision + '</td><td>' + g.recall + '</td><td>' + g.f1 + '</td></tr>'; });
    out.innerHTML = h + '</table><p class="muted">' + esc(r.note) + ' Saved as ' + esc(r.model_file) + '.</p>';
  } catch (e) {
    out.innerHTML = '<p class="error">' + esc(e.message) + '</p>';
  }
}

document.addEventListener('DOMContentLoaded', () => {
  $('#buildBtn').addEventListener('click', buildDatasets);
  $('#trainBtn').addEventListener('click', runTraining);
});
