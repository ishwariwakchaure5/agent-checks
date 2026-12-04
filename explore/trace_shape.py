import json

print("loading...")
data = json.load(open("MAD_full_dataset.json"))

t = data[0]["trace"]
print("keys:", list(t.keys()))
print()
for key, value in t.items():
    text = str(value)
    print(f"[{key}]  type={type(value).__name__}  len={len(text)}")
    print(text[:300].replace("\n", " ")[:300])
    print()
