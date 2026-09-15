import json, math
from collections import Counter
from detect33_v2 import looks_unverified

data = json.load(open("MAD_full_dataset.json"))
order, _ = json.load(open("split.json"))
dev = [data[i] for i in order]

def mcc(tp, fp, fn, tn):
    top = tp * tn - fp * fn
    bot = math.sqrt((tp+fp) * (tp+fn) * (tn+fp) * (tn+fn))
    return top / bot if bot else 0.0

systems = Counter(r["mas_name"] for r in dev)

print(f"{'system':10} {'n':>4} {'base':>6} {'fired':>6} {'prec':>6} {'lift':>6} {'rec':>6} {'MCC':>7}")
for name, n in systems.most_common():
    if n < 80:
        continue
    rows = [r for r in dev if r["mas_name"] == name]
    tp = fp = fn = tn = 0
    for r in rows:
        truth = bool(r["mast_annotation"]["3.3"])
        guess = looks_unverified(r["trace"]["trajectory"])
        if guess and truth: tp += 1
        elif guess: fp += 1
        elif truth: fn += 1
        else: tn += 1

    base = (tp + fn) / len(rows)
    prec = tp / (tp + fp) if tp + fp else 0
    rec = tp / (tp + fn) if tp + fn else 0
    lift = prec / base if base else 0
    print(f"{name:10} {n:>4} {base:>6.2f} {tp+fp:>6} {prec:>6.2f} {lift:>6.2f} {rec:>6.2f} {mcc(tp,fp,fn,tn):>7.3f}")
