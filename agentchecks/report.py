FOOTNOTE = "The length baseline threshold is tuned on the same data it is scored on."
MIN_SUPPORT = 20


def cell(row):
    if row["support"] < MIN_SUPPORT:
        return f"n<{MIN_SUPPORT}"
    lo, hi = row["ci"]
    return f"{row['f1']:.3f} [{lo:.3f}-{hi:.3f}]"


def table(results, mode):
    names = list(results)
    first = results[names[0]][mode]
    systems = sorted(k for k in first if k != "pooled")

    head = ["system", "base rate", "n"] + names
    out = [f"### {mode}", "", "| " + " | ".join(head) + " |", "|" + " --- |" * len(head)]
    for name in systems + [None, "pooled"]:
        if name is None:
            out.append("|" + " |" * len(head))
            continue
        row = first[name]
        base = row["support"] / row["n"] if row["n"] else 0.0
        cells = [name, f"{base:.2f}", str(row["n"])]
        cells += [cell(results[d][mode][name]) for d in names]
        out.append("| " + " | ".join(cells) + " |")

    out += ["", FOOTNOTE, ""]
    return "\n".join(out)


def render(results):
    modes = sorted({m for d in results.values() for m in d})
    return "\n".join(table(results, m) for m in modes)
