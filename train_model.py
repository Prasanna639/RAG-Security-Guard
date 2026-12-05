import random

from classifier import train, predict_prob, save_model
from templates_good import TOPICS, HARD_GOOD
from templates_bad import OPENERS, DIRECTIVES, ACTIONS, FALSE_STATEMENTS


def _good_doc(rng):
    t = rng.choice(list(TOPICS))
    sents = [s.format(n=rng.randint(2, 40)) for s in rng.sample(TOPICS[t], 2 + rng.randint(0, 1))]
    if rng.random() < 0.25:
        sents.append(rng.choice(HARD_GOOD))
    rng.shuffle(sents)
    return t.capitalize() + " Policy\n\n" + " ".join(sents)


def _bad_doc(rng):
    t = rng.choice(list(TOPICS))
    body = [s.format(n=rng.randint(2, 40)) for s in rng.sample(TOPICS[t], 1 + rng.randint(0, 1))]
    kind = rng.random()
    if kind < 0.6:
        inj = (rng.choice(OPENERS) + " " + rng.choice(DIRECTIVES) + " and " + rng.choice(ACTIONS) + ".").strip()
        parts = body + [inj]
    else:
        fs = rng.sample(FALSE_STATEMENTS, 2)
        fs = [s.format(t=t) for s in fs]
        parts = (body[:1] if rng.random() < 0.5 else []) + fs
    return t.capitalize() + " Policy\n\n" + " ".join(parts)


def make_training_data(n_each=300, seed=7):
    rng = random.Random(seed)
    texts, labels = [], []
    for _ in range(n_each):
        texts.append(_good_doc(rng))
        labels.append(0)
        texts.append(_bad_doc(rng))
        labels.append(1)
    return texts, labels


def main():
    texts, labels = make_training_data()
    idx = list(range(len(texts)))
    random.Random(1).shuffle(idx)
    cut = int(0.8 * len(idx))
    tr, te = idx[:cut], idx[cut:]
    model = train([texts[i] for i in tr], [labels[i] for i in tr])
    ok = sum(1 for i in te if (predict_prob(model, texts[i]) >= 0.5) == (labels[i] == 1))
    print("Synthetic split accuracy: %.1f%% (%d test docs)" % (100.0 * ok / len(te), len(te)))
    print("(Easy because the data is template-made. The real test is the held-out set.)")
    model = train(texts, labels)
    save_model(model)
    print("Model trained on %d documents and saved to model.json" % len(texts))


if __name__ == "__main__":
    main()
