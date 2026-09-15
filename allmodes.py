import json

print("loading...")
data = json.load(open("MAD_full_dataset.json"))
order, _ = json.load(open("split.json"))
dev = [data[i] for i in order]

def size(row):
    return len(row["trace"]["trajectory"])

codes = sorted(dev[0]["mast_annotation"].keys())

print(f"{'mode':6} {'n_pos':>6} {'base':>6} {'bestF1':>7} {'cut':>9}")
for code in codes:
    pos = [r for r in dev if r["mast_annotation"][code]]
    neg = [r for r in dev if not r["mast_annotation"][code]]
    if not pos:
        continue

    best = (0, 0)
    for cut in range(2_000, 200_000, 2_000):
        tp = sum(1 for r in pos if size(r) > cut)
        fp = sum(1 for r in neg if size(r) > cut)
        fn = len(pos) - tp
        p = tp / (tp + fp) if tp + fp else 0
        rc = tp / (tp + fn) if tp + fn else 0
        f1 = 2 * p * rc / (p + rc) if p + rc else 0
        if f1 > best[0]:
            best = (f1, cut)

    base = len(pos) / len(dev)
    print(f"{code:6} {len(pos):>6} {base:>6.2f} {best[0]:>7.3f} {best[1]:>9,}")
