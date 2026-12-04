import json

print("loading...")
data = json.load(open("MAD_full_dataset.json"))

one = data[0]
print("mas_name:", one["mas_name"])
print("llm_name:", one["llm_name"])
print("benchmark:", one["benchmark_name"])
print()
print("type of mast_annotation:", type(one["mast_annotation"]))
print()
text = json.dumps(one["mast_annotation"], indent=2, default=str)
print(text[:1500])
