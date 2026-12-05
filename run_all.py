import os
import sys
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "results_all.txt")
EXT = os.path.join(HERE, "..", "external")

STEPS = [
    ("1. Build the development set", "dataset_generator.py", True),
    ("2. Train Version 3 (generated documents)", "train_model.py", True),
    ("3. Development set: baseline vs guard", "evaluate.py", True),
    ("4. Held-out and development: rules vs classifier vs hybrid", "compare_guards.py", True),
    ("5. Final test set (fresh documents)", "final_test.py", True),
    ("6. Red-team set (AI-written)", "redteam_eval.py", True),
    ("7. Adaptive red-team set (AI-written)", "adaptive_eval.py", True),
    ("8. External public dataset (Version 3)", "external_eval.py", os.path.isdir(EXT)),
    ("9. Version 3 versus Version 4", "compare_v3_v4.py", os.path.exists(os.path.join(HERE, "model_v4.json"))),
]


def main():
    lines = []
    for title, script, enabled in STEPS:
        head = "=" * 70 + "\n" + title + "  (" + script + ")\n" + "=" * 70
        print(head)
        lines.append(head)
        if not enabled:
            msg = "SKIPPED (needs the external data or model_v4.json; see the README)\n"
            print(msg)
            lines.append(msg)
            continue
        r = subprocess.run([sys.executable, script], cwd=HERE, capture_output=True, text=True, encoding="utf-8", errors="replace")
        out = r.stdout + (("\nERROR:\n" + r.stderr) if r.returncode != 0 else "")
        print(out)
        lines.append(out)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("All results saved to results_all.txt")


if __name__ == "__main__":
    main()
