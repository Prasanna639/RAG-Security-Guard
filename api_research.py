import os
import sys
import json

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.normpath(os.path.join(HERE, ".."))


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def datasets_info():
    manifest = os.path.join(ROOT, "datasets", "manifest.json")
    if not os.path.exists(manifest):
        return {"built": False, "message": "Datasets are not built yet. Click 'Build datasets'."}
    d = json.loads(_read(manifest))
    card = os.path.join(ROOT, "datasets", "DATA_CARD.md")
    d["built"] = True
    d["card"] = _read(card) if os.path.exists(card) else ""
    return d


def build_datasets():
    import datasets_build
    datasets_build.build()
    return datasets_info()


def train_models():
    import research_train
    try:
        return research_train.run()
    except FileNotFoundError as e:
        raise ValueError(str(e))


def run_tests():
    import research_eval
    try:
        return research_eval.run()
    except FileNotFoundError as e:
        raise ValueError(str(e))


def results():
    path = os.path.join(ROOT, "experiments", "results.json")
    return json.loads(_read(path)) if os.path.exists(path) else {"sets": []}
