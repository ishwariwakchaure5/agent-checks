import json
from collections import Counter
from detect33_v2 import looks_unverified

data = json.load(open("MAD_full_dataset.json"))
order, _ = json.load(open("split.json"))
dev = [data[i] for i in order]

systems = Counter(r["mas_name"] for r in dev)

print(f"{'system':12} {'n':>5} {'floor':>7} {'words':>7}")
for name, n in systems.most_common():
    if n < 80:
        continue
    rows = [r for r in dev if r["mas_name"] == name]
    tp = fp = fn = 0
    for r in rows:
        truth = bool(r["mast_annotation"]["3.3"])
        guess = looks_unverified(r["trace"]["trajectory"])
        if guess and truth: tp += 1
        elif guess: fp += 1
        elif truth: fn += 1
    p = tp/(tp+fp) if tp+fp else 0
    rc = tp/(tp+fn) if tp+fn else 0
    f1 = 2*p*rc/(p+rc) if p+rc else 0
    b = sum(1 for r in rows if r["mast_annotation"]["3.3"])/len(rows)
    print(f"{name:12} {n:>5} {2*b/(1+b):>7.3f} {f1:>7.3f}")
