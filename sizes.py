import json
from collections import Counter

print("loading...")
data = json.load(open("MAD_full_dataset.json"))

modes = Counter()
clean = 0
for record in data:
    ann = record["mast_annotation"]
    hits = [code for code, flag in ann.items() if flag]
    if not hits:
        clean += 1
    for code in hits:
        modes[code] += 1

print("total records:", len(data))
print("no failure at all:", clean)
print()
for code in sorted(modes):
    print(code, modes[code])
