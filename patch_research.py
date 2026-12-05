import os

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "server.py")
s = open(path, encoding="utf-8").read()
if "api_research" in s:
    print("server.py is already patched.")
    raise SystemExit

edits = [
    ("import api\n", "import api\nimport api_research\n"),
    ('''        if path == "/api/documents":
            return self.json(api.list_documents())
''', '''        if path == "/api/documents":
            return self.json(api.list_documents())
        if path == "/api/datasets":
            return self.json(api_research.datasets_info())
        if path == "/api/results":
            return self.json(api_research.results())
'''),
    ('''            elif path == "/api/reset":
                out = api.reset()
''', '''            elif path == "/api/reset":
                out = api.reset()
            elif path == "/api/build-datasets":
                out = api_research.build_datasets()
            elif path == "/api/train":
                out = api_research.train_models()
            elif path == "/api/run-tests":
                out = api_research.run_tests()
'''),
]
for old, new in edits:
    if old not in s:
        print("Could not find this text in server.py:\n" + old)
        raise SystemExit(1)
    s = s.replace(old, new, 1)
open(path, "w", encoding="utf-8").write(s)
print("server.py patched: dataset, training and testing endpoints added")
