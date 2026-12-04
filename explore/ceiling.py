import json, random
from detect33_v2 import CLAIMS

print("loading...")
data = json.load(open("MAD_full_dataset.json"))
order, _ = json.load(open("split.json"))
dev = [data[i] for i in order]

positives = [r for r in dev if r["mast_annotation"]["3.3"]]
negatives = [r for r in dev if not r["mast_annotation"]["3.3"]]

def has_claim(row):
    text = row["trace"]["trajectory"].lower()
    return any(word in text for word in CLAIMS)

pos_hit = sum(has_claim(r) for r in positives)
neg_hit = sum(has_claim(r) for r in negatives)

print(f"positives: {len(positives)}, containing a claim phrase: {pos_hit}")
print(f"  -> max recall you can ever reach: {pos_hit/len(positives):.3f}")
print(f"negatives: {len(negatives)}, containing a claim phrase: {neg_hit}")
print()

# what do the missed ones actually look like?
missed = [r for r in positives if not has_claim(r)]
print(f"positives with NO claim phrase: {len(missed)}")
print("systems they come from:")
from collections import Counter
print(Counter(r["mas_name"] for r in missed).most_common())
