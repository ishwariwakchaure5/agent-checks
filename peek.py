import json

with open("MAD_human_labelled_dataset.json") as f:
    data = json.load(f)

print("records:", len(data))
print("fields:", list(data[0].keys()))
print()

one = data[0]
for key, value in one.items():
    text = str(value)
    if len(text) > 400:
        text = text[:400] + " ...[cut]"
    print(key, "=", text)
    print()
