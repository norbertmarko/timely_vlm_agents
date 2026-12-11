"""Figure style for an IEEE two-column conference paper (IAVVC 2027 uses the IEEE conference
template): 3.5 in single column, 7.16 in across both, Times-like text at 8.5-9 pt, so include the
figures at \\columnwidth. Liberation Serif is TrueType and embeds cleanly as Type 42; an OpenType
font such as Nimbus Roman does not.

Colour follows the entity: each strategy keeps one hue in every figure. The eight-slot
categorical order below was checked with a colour-vision-deficiency validator (adjacent pairs
>= 11.8 Delta E under protanopia; four slots are under 3:1 contrast on white, so every figure
also labels them directly or has a table).
"""

from __future__ import annotations

import matplotlib as mpl

COLUMN_IN = 3.5
DOUBLE_IN = 7.16

INK = "#191919"
INK_2 = "#666666"
GRID = "#e7e7e7"
NEUTRAL = "#bdbdbd"

CATEGORICAL = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]

# One-hue sequential ramp (blue), light to dark, for magnitudes such as TCR heatmaps.
BLUES = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
# Second sequential hue (orange) for the failure kinds, ordered by how close they came.
ORANGES = ["#fcd9c3", "#f8b48c", "#f48c57", "#d9622a", "#a3461b"]

# Verdicts: blue as in the outcome figure (green against red fails for colour-blind readers); always
# with a different marker shape as well.
CORRECT = "#1757ac"
WRONG = "#c62828"


def strategy_colors(order: list[str]) -> dict[str, str]:
    return {key: CATEGORICAL[i % len(CATEGORICAL)] for i, key in enumerate(order)}


def apply() -> None:
    mpl.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Liberation Serif", "Times New Roman", "Times", "Nimbus Roman", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": 9,
        "axes.titlesize": 9,
        "axes.labelsize": 9,
        "xtick.labelsize": 8.5,
        "ytick.labelsize": 8.5,
        "legend.fontsize": 8.5,
        "axes.edgecolor": INK_2,
        "axes.labelcolor": INK,
        "axes.linewidth": 0.6,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.color": GRID,
        "grid.linewidth": 0.5,
        "axes.axisbelow": True,
        "xtick.color": INK_2,
        "ytick.color": INK_2,
        "xtick.labelcolor": INK,
        "ytick.labelcolor": INK,
        "xtick.major.width": 0.8,
        "ytick.major.width": 0.8,
        "xtick.major.size": 3.5,
        "ytick.major.size": 3.5,
        "legend.frameon": False,
        "lines.linewidth": 1.4,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.02,
        "savefig.dpi": 300,
    })
