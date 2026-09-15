import json, math

print("loading...")
data = json.load(open("MAD_full_dataset.json"))
order, _ = json.load(open("split.json"))
dev = [data[i] for i in order]

def size(row):
    return len(row["trace"]["trajectory"])

pos = [r for r in dev if r["mast_annotation"]["3.3"]]
neg = [r for r in dev if not r["mast_annotation"]["3.3"]]

def median(rows):
    v = sorted(size(r) for r in rows)
    return v[len(v)//2]

print(f"median length, positives: {median(pos):,}")
print(f"median length, negatives: {median(neg):,}")
print()

# the dumbest possible detector: "long trace = failure"
best = None
for cut in range(10_000, 400_000, 10_000):
    tp = sum(1 for r in pos if size(r) > cut)
    fp = sum(1 for r in neg if size(r) > cut)
    fn = len(pos) - tp
    p = tp / (tp + fp) if tp + fp else 0
    rc = tp / (tp + fn) if tp + fn else 0
    f1 = 2 * p * rc / (p + rc) if p + rc else 0
    if best is None or f1 > best[0]:
        best = (f1, cut, p, rc)

f1, cut, p, rc = best
print(f"best length-only detector: cut at {cut:,} chars")
print(f"  precision {p:.3f}  recall {rc:.3f}  F1 {f1:.3f}")
print()
print("your word detector so far:      F1 0.307")
