FOOTNOTE = "The length baseline threshold is tuned on the same data it is scored on."
POOLED_NOTE = "pooled is shown only when every system is parsed."
MIN_SUPPORT = 20


def cell(row):
    if row.get("not_parsed"):
        return "not parsed"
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
        for d in names:
            covered = results[d][mode]
            partial = any(v.get("not_parsed") for k, v in covered.items() if k != "pooled")
            if name == "pooled" and partial:
                cells.append("-")
            else:
                cells.append(cell(covered[name]))
        out.append("| " + " | ".join(cells) + " |")

    out += ["", FOOTNOTE, POOLED_NOTE, ""]
    return "\n".join(out)


def render(results):
    modes = sorted({m for d in results.values() for m in d})
    return "\n".join(table(results, m) for m in modes)


COVER_SCOPE = "Dev records, after dropping duplicate traces."
COVER_NOTE = "AG2: 16 GSM traces in a YAML-like format are not parsed."


def coverage_table(rows):
    head = ["system", "records", "parsed", "median turns", "turns min-max", "text kept"]
    out = [COVER_SCOPE, "", "| " + " | ".join(head) + " |", "|" + " --- |" * len(head)]
    for row in rows:
        if not row["parsed"]:
            cells = [row["system"], str(row["n"]), "not parsed", "-", "-", "-"]
        else:
            cells = [
                row["system"],
                str(row["n"]),
                f"{row['parsed']} ({row['parsed'] / row['n'] * 100:.0f}%)",
                f"{row['median']:.0f}",
                f"{row['low']}-{row['high']}",
                f"{row['kept'] * 100:.0f}%",
            ]
        out.append("| " + " | ".join(cells) + " |")
    out += ["", COVER_NOTE, ""]
    return "\n".join(out)
