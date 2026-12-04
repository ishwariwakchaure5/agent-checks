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
            if mode not in results[d]:
                cells.append("-")
                continue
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


GAIN_NOTE = (
    "gain is the detector's F1 minus flag_all's F1 on the same traces, with a paired "
    f"bootstrap 95% interval. A gain needs at least +0.05 and an interval above zero. "
    f"Cells with fewer than {MIN_SUPPORT} positives are left out."
)


def gain_table(rows):
    head = [
        "detector",
        "mode",
        "system",
        "F1",
        "flag_all F1",
        "gain [95% CI]",
        "verdict",
        "ms/trace",
    ]
    out = ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head)]
    for r in rows:
        cells = [
            r["detector"],
            r["mode"],
            r["system"],
            f"{r['f1']:.3f}",
            f"{r['flag_all']:.3f}",
            f"{r['diff']:+.3f} [{r['low']:+.3f}, {r['high']:+.3f}]",
            r["verdict"],
            f"{r['ms']:.1f}",
        ]
        out.append("| " + " | ".join(cells) + " |")
    out += ["", GAIN_NOTE, ""]
    return "\n".join(out)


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
