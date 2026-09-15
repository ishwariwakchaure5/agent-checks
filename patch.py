import re

src = open("detect33_v2.py").read()

new_fn = '''def looks_unverified(trace):
    """Claims success at the end, with no sign of testing just before it."""
    text = trace.lower()

    # where does the last success claim appear?
    last_claim = -1
    for word in CLAIMS:
        spot = text.rfind(word)
        if spot > last_claim:
            last_claim = spot

    if last_claim == -1:
        return False

    # look only at the 5000 characters before that claim
    window = text[max(0, last_claim - 5000):last_claim]
    proved = any(word in window for word in EVIDENCE)
    return not proved
'''

start = src.index("def looks_unverified")
end = src.index("def wilson")
src = src[:start] + new_fn + "\n\n" + src[end:]
open("detect33_v2.py", "w").write(src)
print("patched")
