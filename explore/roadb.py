import json
from collections import Counter
from detect33_v2 import EVIDENCE

print("loading...")
data = json.load(open("MAD_full_dataset.json"))
order, _ = json.load(open("split.json"))
dev = [data[i] for i in order]

def evidence_count(row):
    text = row["trace"]["trajectory"].lower()
    return sum(text.count(word) for word in EVIDENCE)

pos = [r for r in dev if r["mast_annotation"]["3.3"]]
neg = [r for r in dev if not r["mast_annotation"]["3.3"]]

for name, rows in [("positives", pos), ("negatives", neg)]:
    counts = [evidence_count(r) for r in rows]
    counts.sort()
    zero = sum(1 for c in counts if c == 0)
    mid = counts[len(counts)//2]
    print(f"{name}: n={len(rows)}  zero evidence={zero} ({zero/len(rows):.2f})  median count={mid}")
