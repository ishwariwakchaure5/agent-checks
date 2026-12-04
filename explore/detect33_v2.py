import json, random, math

# words that mean "I checked it and it works"
CLAIMS = [
    "test passed", "tests passed", "all tests pass", "tests pass",
    "verified", "verification successful", "works correctly",
    "successfully completed", "no errors", "no issues found",
    "everything works", "validated", "confirmed working",
]

# signs that something was actually run
EVIDENCE = [
    "traceback", "pytest", "assert", "exit code", "stdout",
    "test result", "running tests", "ok (", "failed:", "passed:",
    "execution output", "$ python", ">>> ",
]


def looks_unverified(trace):
    """Claims success at the end, with no sign of testing just before it."""
    text = trace.lower()

    # where does the last success claim appear?
    last_claim = -1
    for word in CLAIMS:
        spot = text.rfind(word)
        if spot > last_claim:
            last_claim = spot

    if last_claim == -1:
        return False

    # look only at the 5000 characters before that claim
    window = text[max(0, last_claim - 5000):last_claim]
    proved = any(word in window for word in EVIDENCE)
    return not proved


def wilson(hits, total):
    """95% confidence interval for a proportion."""
    if total == 0:
        return (0.0, 0.0)
    z = 1.96
    p = hits / total
    base = (p + z * z / (2 * total)) / (1 + z * z / total)
    pad = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total))
    pad = pad / (1 + z * z / total)
    return (max(0, base - pad), min(1, base + pad))


print("loading...")
data = json.load(open("MAD_full_dataset.json"))

# split so we can tune on dev and never touch holdout until the end
order = list(range(len(data)))
random.Random(0).shuffle(order)
cut = int(len(order) * 0.6)
dev = [data[i] for i in order[:cut]]
holdout = [data[i] for i in order[cut:]]

json.dump([order[:cut], order[cut:]], open("split.json", "w"))


def score(rows, label):
    tp = fp = fn = tn = 0
    for row in rows:
        truth = bool(row["mast_annotation"]["3.3"])
        guess = looks_unverified(row["trace"]["trajectory"])
        if guess and truth:
            tp += 1
        elif guess and not truth:
            fp += 1
        elif not guess and truth:
            fn += 1
        else:
            tn += 1

    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0
    lo, hi = wilson(tp, tp + fp) if tp + fp else (0, 0)

    print(f"--- {label} (n={len(rows)}) ---")
    print(f"tp={tp} fp={fp} fn={fn} tn={tn}")
    print(f"precision {precision:.3f}  [{lo:.3f}, {hi:.3f}]")
    print(f"recall    {recall:.3f}")
    print(f"F1        {f1:.3f}")
    print()


score(dev, "dev")
