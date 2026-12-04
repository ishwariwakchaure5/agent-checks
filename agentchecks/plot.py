import json

from .data import MODES
from .detectors.base import PARSED

# the order rows appear in, with a short readable name for each mode
ROWS = [
    ("1.3", "step repetition"),
    ("1.5", "unaware of termination"),
    ("2.2", "no clarification"),
    ("2.3", "task derailment"),
    ("2.5", "ignored input"),
    ("3.1", "premature termination"),
    ("3.2", "verification (3.2)"),
    ("3.3", "verification (3.3)"),
    ("1.1", "disobey task"),
    ("2.6", "reasoning-action mismatch"),
]
LIMIT = 0.4  # gains beyond this get the darkest colour

# diverging blue <-> red with a neutral gray at zero, one set per theme
THEMES = {
    "light": {
        "surface": "#fcfcfb",
        "ink": "#0b0b0b",
        "muted": "#52514e",
        "line": "#d9d8d3",
        "colors": ["#e34948", "#f0efec", "#2a78d6"],
    },
    "dark": {
        "surface": "#1a1a19",
        "ink": "#f0efec",
        "muted": "#c3c2b7",
        "line": "#3d3d3a",
        "colors": ["#e66767", "#383835", "#3987e5"],
    },
}


def grid(gains):
    # cells[row][column] is the gain row for that mode and system, or None
    by_key = {(g["mode"], g["system"]): g for g in gains}
    cells = []
    for code, _ in ROWS:
        cells.append([by_key.get((MODES[code].id, system)) for system in PARSED])
    return cells


def text_color(rgb, theme):
    # dark ink on light cells, light ink on dark cells
    r, g, b = rgb[:3]
    light = 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.5
    return THEMES["light"]["ink"] if light else THEMES["dark"]["ink"]


def label_for(cell, has_detector):
    if not has_detector:
        return "no rule"
    if cell is None:
        return "n<20"
    mark = " *" if cell["verdict"] == "gain" else ""
    return f"{cell['diff']:+.2f}{mark}"


GAP = 0.03  # space between cells, as a share of one cell
TITLE = "Gain in F1 over flagging every trace"
KEY = (
    "Blue: the detector beats flagging every trace. Red: it does worse. "
    "* and bold: a gain of at least +0.05 with a 95% interval above zero. "
    "Dev split, paired bootstrap."
)


def draw_cells(ax, gains, theme, cmap, norm):
    import matplotlib.pyplot as plt

    detected = {g["mode"] for g in gains}
    for i, row in enumerate(grid(gains)):
        has_detector = MODES[ROWS[i][0]].id in detected
        for j, cell in enumerate(row):
            if cell is None:
                fill, ink, edge = theme["surface"], theme["muted"], theme["line"]
            else:
                fill = cmap(norm(cell["diff"]))
                ink, edge = text_color(fill, theme), fill
            size = 1 - 2 * GAP
            ax.add_patch(plt.Rectangle((j + GAP, i + GAP), size, size, facecolor=fill,
                                       edgecolor=edge, linewidth=1))  # fmt: skip
            bold = cell is not None and cell["verdict"] == "gain"
            ax.text(j + 0.5, i + 0.5, label_for(cell, has_detector), ha="center", va="center",
                    color=ink, fontsize=11, fontweight="bold" if bold else "normal")  # fmt: skip


def style_axes(ax, theme):
    ax.set_facecolor(theme["surface"])
    ax.set_xlim(0, len(PARSED))
    ax.set_ylim(len(ROWS), 0)
    ax.set_xticks([j + 0.5 for j in range(len(PARSED))], PARSED)
    ax.set_yticks([i + 0.5 for i in range(len(ROWS))], [f"{c}  {n}" for c, n in ROWS])
    ax.xaxis.tick_top()
    ax.tick_params(length=0, colors=theme["ink"], labelsize=11)
    for side in ax.spines.values():
        side.set_visible(False)


def draw(gains, theme_name, path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap, Normalize

    theme = THEMES[theme_name]
    cmap = LinearSegmentedColormap.from_list("gain", theme["colors"])
    norm = Normalize(-LIMIT, LIMIT)
    plt.rcParams["svg.hashsalt"] = "agentchecks"  # same file on every run
    plt.rcParams["font.family"] = (
        "DejaVu Sans"  # ships with matplotlib, so it looks the same everywhere
    )

    fig, ax = plt.subplots(figsize=(9, 7), facecolor=theme["surface"])
    draw_cells(ax, gains, theme, cmap, norm)
    style_axes(ax, theme)
    fig.suptitle(TITLE, x=0.02, ha="left", color=theme["ink"], fontsize=14, fontweight="bold")
    fig.text(0.02, 0.02, KEY, color=theme["muted"], fontsize=9, wrap=True)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(path, facecolor=theme["surface"], metadata={"Date": None})
    plt.close(fig)


def plot(gains_file, out_dir):
    try:
        import matplotlib  # noqa: F401
    except ImportError:
        raise SystemExit('error: plotting needs matplotlib. Run: pip install -e ".[plot]"')
    gains = json.loads(gains_file.read_text())
    paths = []
    for name in THEMES:
        path = out_dir / f"gains-{name}.svg"
        draw(gains, name, path)
        paths.append(path)
    return paths
