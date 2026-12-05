import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from classifier import train, save_model
from train_model import make_training_data
from external_eval import get_file, load_rows

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "model_v4.json")


def main():
    texts, labels = make_training_data()
    n_synth = len(texts)
    ext = load_rows(get_file("train"))
    for t, y in ext:
        texts.append(t)
        labels.append(y)
    n_bad = sum(1 for _, y in ext if y == 1)
    print("Generated documents:", n_synth)
    print("Real external TRAIN prompts: %d (%d injection, %d normal)" % (len(ext), n_bad, len(ext) - n_bad))
    print("(The external TEST part is NOT used for training.)")
    model = train(texts, labels)
    save_model(model, OUT)
    print("Version 4 model saved to model_v4.json (Version 3 model.json is unchanged).")


if __name__ == "__main__":
    main()
