import json
from collections import Counter

print("loading...")
data = json.load(open("MAD_full_dataset.json"))
order, _ = json.load(open("split.json"))
dev = [data[i] for i in order]

def size(row):
    return len(row["trace"]["trajectory"])

def best_f1(pos, neg):
    best = 0
    for cut in range(1_000, 200_000, 1_000):
        tp = sum(1 for r in pos if size(r) > cut)
        fp = sum(1 for r in neg if size(r) > cut)
        fn = len(pos) - tp
        p = tp / (tp + fp) if tp + fp else 0
        rc = tp / (tp + fn) if tp + fn else 0
        f1 = 2 * p * rc / (p + rc) if p + rc else 0
        best = max(best, f1)
    return best

systems = Counter(r["mas_name"] for r in dev)
print("traces per system:", systems.most_common())
print()

code = "3.3"
for name, n in systems.most_common():
    if n < 80:
        continue
    rows = [r for r in dev if r["mas_name"] == name]
    pos = [r for r in rows if r["mast_annotation"][code]]
    neg = [r for r in rows if not r["mast_annotation"][code]]
    if not pos or not neg:
        print(f"{name:12} n={n:<5} (all one class, skipped)")
        continue
    b = len(pos) / len(rows)
    floor = 2 * b / (1 + b)
    print(f"{name:12} n={n:<5} base={b:.2f}  floor={floor:.3f}  length={best_f1(pos,neg):.3f}")
