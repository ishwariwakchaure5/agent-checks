import json
from collections import Counter

data = json.load(open("MAD_human_labelled_dataset.json"))

counts = Counter()
for record in data:
    for item in record["annotations"]:
        name = item["failure mode"].split("\n")[0]
        votes = [item["annotator_1"], item["annotator_2"], item["annotator_3"]]
        if sum(bool(v) for v in votes) >= 2:
            counts[name] += 1

for name, n in counts.most_common():
    print(n, "|", name)
