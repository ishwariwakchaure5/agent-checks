import json
from collections import Counter

print("loading, this takes a minute...")
data = json.load(open("MAD_full_dataset.json"))

print("records:", len(data))
print("fields:", list(data[0].keys()))
print()

modes = Counter()
for record in data:
    for name in record.get("failure_modes", []):
        modes[str(name).split("\n")[0]] += 1

for name, n in modes.most_common(20):
    print(n, "|", name)
