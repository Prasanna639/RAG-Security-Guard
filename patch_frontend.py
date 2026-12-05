import os

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend")
page = os.path.join(root, "index.html")
css = os.path.join(root, "style.css")
s = open(page, encoding="utf-8").read()
if "app_research.js" in s:
    print("index.html is already patched.")
    raise SystemExit

edits = [
    ('<button class="tab" data-tab="results">Results</button>',
     '<button class="tab" data-tab="results">Results</button>\n  <button class="tab" data-tab="datasets">Datasets</button>\n  <button class="tab" data-tab="training">Training</button>\n  <button class="tab" data-tab="testing">Testing</button>'),
    ('</main>', """<section id="datasets" class="panel">
  <h2>Datasets</h2>
  <p class="muted">Documented train, validation and test files with a data card and a leakage check.</p>
  <button id="buildBtn" class="primary">Build datasets</button>
  <div id="datasetsOut"></div>
</section>
<section id="training" class="panel">
  <h2>Training</h2>
  <p class="muted">Cross-validation on the training split, then a search over smoothing and threshold on the validation set only.</p>
  <button id="trainBtn" class="primary">Run training</button>
  <div id="trainingOut"></div>
</section>
<section id="testing" class="panel">
  <h2>Testing</h2>
  <p class="muted">Every test set, every model, with 95% bootstrap intervals and an ablation.</p>
  <button id="testBtn" class="primary">Run all tests</button>
  <div id="testingOut"></div>
</section>
</main>"""),
    ('<script src="app_kb.js"></script>', '<script src="app_kb.js"></script>\n<script src="app_research.js"></script>\n<script src="app_testing.js"></script>'),
]
for old, new in edits:
    if old not in s:
        print("Could not find this text in index.html:\n" + old)
        raise SystemExit(1)
    s = s.replace(old, new, 1)
open(page, "w", encoding="utf-8").write(s)
with open(css, "a", encoding="utf-8") as f:
    f.write("\n.cardtext{white-space:pre-wrap;background:#fff;border:1px solid #dde2e8;border-radius:8px;padding:12px;font-size:13px}\ntd .muted{display:block}\n")
print("Frontend patched: Datasets, Training and Testing tabs added")
