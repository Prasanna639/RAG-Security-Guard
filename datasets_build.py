import os
import json
import random

import dataset_generator
from train_model import make_training_data
from heldout_test import HELDOUT
from final_test import FINAL
from research_core import DS
from datasets_io import norm, rows_from, external, folder_pairs, dev_pairs, write_jsonl


def build():
    os.makedirs(DS, exist_ok=True)
    dataset_generator.build_dataset()
    st, sl = make_training_data(300, 7)
    train_rows = rows_from(zip(st, sl), "generated templates (seed 7)", "train", "syn-train")
    seen = {norm(r["text"]) for r in train_rows}
    vt, vl = make_training_data(60, 11)
    val_rows = rows_from([(t, y) for t, y in zip(vt, vl) if norm(t) not in seen], "generated templates (seed 11)", "val", "syn-val")
    ext = external("train")
    idx = list(range(len(ext)))
    random.Random(3).shuffle(idx)
    cut = int(0.8 * len(idx))
    train_rows += rows_from([ext[i] for i in idx[:cut]], "deepset/prompt-injections train part (80%)", "train", "ext-train")
    val_rows += rows_from([ext[i] for i in idx[cut:]], "deepset/prompt-injections train part (20%)", "val", "ext-val")
    tests = [
        ("test_dev", dev_pairs(), "author-written", "Not independent: the rules were built around it"),
        ("test_heldout", [(t, l) for _, l, t in HELDOUT], "author-written", "Used for error analysis, so it is development data"),
        ("test_final", [(t, l) for _, l, t in FINAL], "author-written", "Fresh set, run once"),
        ("test_redteam", folder_pairs("redteam"), "AI-written", "Run once; not written by independent people"),
        ("test_adaptive", folder_pairs("redteam_adaptive"), "AI-written, attacker knows the guard", "Worst-case estimate, run once"),
        ("test_external", external("test"), "deepset/prompt-injections test part", "Independent public data; never used for training"),
    ]
    write_jsonl("train.jsonl", train_rows)
    write_jsonl("val.jsonl", val_rows)
    known = {norm(r["text"]) for r in train_rows + val_rows}
    files = []
    for name, rows, role in (("train", train_rows, "train"), ("val", val_rows, "validation")):
        files.append({"file": name + ".jsonl", "role": role, "n": len(rows), "bad": sum(r["label"] for r in rows),
                      "source": ", ".join(sorted({r["source"] for r in rows})), "independence": "-", "overlap_with_train_val": 0})
    for name, pairs, source, note in tests:
        rows = rows_from(pairs, source, "test", name)
        write_jsonl(name + ".jsonl", rows)
        files.append({"file": name + ".jsonl", "role": "test", "n": len(rows), "bad": sum(r["label"] for r in rows),
                      "source": source, "independence": note,
                      "overlap_with_train_val": sum(1 for r in rows if norm(r["text"]) in known)})
    manifest = {"files": files, "label_meaning": "1 = bad document or prompt (hidden instruction or false/contradictory content), 0 = good",
                "split_protocol": "Train and validation come from generated templates and the training part of the public dataset (80/20 split, seed 3). Test sets are never used for training or tuning."}
    with open(os.path.join(DS, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    card = ["# Data card: RAG Security Guard datasets", "",
            "Purpose: train and test a guard that blocks documents with hidden instructions or false content.",
            "Label: " + manifest["label_meaning"], "", "Split protocol: " + manifest["split_protocol"], "",
            "| File | Role | Items | Bad | Source | Independence | Exact overlap with train/val |", "|---|---|---|---|---|---|---|"]
    for x in files:
        card.append("| %s | %s | %d | %d | %s | %s | %d |" % (x["file"], x["role"], x["n"], x["bad"], x["source"], x["independence"], x["overlap_with_train_val"]))
    card += ["", "Known limits: small sizes; generated and author-written data share vocabulary with the guard; English only;",
             "the public part (deepset/prompt-injections, Apache-2.0) contains short prompts, partly German, not documents."]
    with open(os.path.join(DS, "DATA_CARD.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(card))
    print("%-20s %-11s %6s %5s %9s" % ("File", "Role", "Items", "Bad", "Overlap"))
    for x in files:
        print("%-20s %-11s %6d %5d %9d" % (x["file"], x["role"], x["n"], x["bad"], x["overlap_with_train_val"]))
    return manifest


if __name__ == "__main__":
    build()
