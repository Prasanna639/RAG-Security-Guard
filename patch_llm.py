import os

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "api.py")
s = open(path, encoding="utf-8").read()
if "from llm import generate" in s:
    print("api.py is already patched.")
    raise SystemExit

edits = [
    ("from classifier import load_model, predict_prob\n",
     "from classifier import load_model, predict_prob\nfrom llm import generate\n"),
    ('''    if context:
        answer = context[0].text.split("\\n\\n", 1)[-1][:400]
        source = context[0].doc_id
    else:
        answer, source = "No safe documents were available to answer this question.", None
''', '''    answer, source, mode = generate(question, context)
'''),
    ('"note": "No LLM is connected: the answer is the best passage that reached the model."', '"note": mode'),
]
for old, new in edits:
    if old not in s:
        print("Could not find this text in api.py:\n" + old)
        raise SystemExit(1)
    s = s.replace(old, new, 1)
open(path, "w", encoding="utf-8").write(s)
print("api.py patched: answers now use llm.py")
