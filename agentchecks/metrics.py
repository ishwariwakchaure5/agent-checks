import random


def _pct(values, p):
    # linear interpolation between the two nearest ranks
    k = (len(values) - 1) * p
    lo = int(k)
    hi = min(lo + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (k - lo)


def prf(y_true, y_pred):
    if len(y_true) != len(y_pred):
        raise ValueError(f"length mismatch: {len(y_true)} true, {len(y_pred)} pred")
    tp = sum(1 for t, p in zip(y_true, y_pred) if t and p)
    fp = sum(1 for t, p in zip(y_true, y_pred) if p and not t)
    fn = sum(1 for t, p in zip(y_true, y_pred) if t and not p)
    return {
        "precision": tp / (tp + fp) if tp + fp else 0.0,
        "recall": tp / (tp + fn) if tp + fn else 0.0,
        "f1": 2 * tp / (2 * tp + fp + fn) if tp else 0.0,
        "support": tp + fn,
        "n": len(y_true),
    }


def bootstrap_f1(y_true, y_pred, n=1000, seed=0):
    if len(y_true) != len(y_pred):
        raise ValueError(f"length mismatch: {len(y_true)} true, {len(y_pred)} pred")
    if not any(y_true):
        return (0.0, 0.0)

    rng = random.Random(seed)
    # 1 = true positive, 2 = false positive, 3 = false negative, 0 = true negative
    cats = [1 if t and p else 2 if p else 3 if t else 0 for t, p in zip(y_true, y_pred)]
    size = len(cats)
    scores = []
    for _ in range(n):
        draw = rng.choices(cats, k=size)
        tp, fp, fn = draw.count(1), draw.count(2), draw.count(3)
        scores.append(2 * tp / (2 * tp + fp + fn) if tp else 0.0)

    scores.sort()
    return (_pct(scores, 0.025), _pct(scores, 0.975))


def per_system(y_true, y_pred, systems, n=1000, seed=0):
    if not len(y_true) == len(y_pred) == len(systems):
        raise ValueError("y_true, y_pred and systems must be the same length")

    out = {}
    for name in sorted(set(systems)):
        ix = [i for i, s in enumerate(systems) if s == name]
        true = [y_true[i] for i in ix]
        pred = [y_pred[i] for i in ix]
        row = prf(true, pred)
        row["ci"] = bootstrap_f1(true, pred, n=n, seed=seed)
        out[name] = row

    pooled = prf(y_true, y_pred)
    pooled["ci"] = bootstrap_f1(y_true, y_pred, n=n, seed=seed)
    out["pooled"] = pooled
    return out
