import sys
import os
import matplotlib.pyplot as plt
from fisim.report import get_summary


def configure_style():
    plt.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": [
                "STIXGeneral",
                "Times New Roman",
                "Nimbus Roman",
                "DejaVu Serif",
            ],
            "font.size": 9.5,
            "axes.titlesize": 10.5,
            "axes.labelsize": 9.5,
            "xtick.labelsize": 8.5,
            "ytick.labelsize": 9.0,
            "legend.fontsize": 8.5,
            "axes.linewidth": 0.8,
            "hatch.linewidth": 0.5,
        }
    )


def campaign_sort_key(item):
    name = item["campaign"]
    model = name.split(",")[0].strip().lower()
    if model == "skip":
        model_rank = 0
    elif model == "flip":
        model_rank = 1
    else:
        model_rank = 2
    return (model_rank, name)


def draw_outcomes(rows, output_path):
    configure_style()

    rows = sorted(rows, key=campaign_sort_key)

    labels = [
        "bypass",
        "counter",
        "crash",
        "hang",
        "no effect",
    ]
    display_labels = {
        "bypass": "Bypass",
        "counter": "Try counter wrong",
        "crash": "Crash",
        "hang": "Hang",
        "no effect": "No effect",
    }
    colors = {
        "bypass": "#8b1a1a",
        "counter": "#d48a2a",
        "crash": "#a9a9a9",
        "hang": "#cbd2d9",
        "no effect": "#f4f5f7",
    }
    hatches = {
        "bypass": "",
        "counter": "/",
        "crash": "\\",
        "hang": "",
        "no effect": "",
    }

    names = []
    for item in rows:
        names.append(item["campaign"])

    y_pos = []
    y = 0.0
    prev_model = None
    split_y = None
    for item in rows:
        model = item["campaign"].split(",")[0].strip()
        if prev_model is not None and model != prev_model:
            y += 0.45
            split_y = y - 0.725
        y_pos.append(y)
        prev_model = model
        y += 1.0

    lefts = [0.0] * len(rows)

    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    ax.set_axisbelow(True)
    ax.xaxis.grid(True, linestyle="--", linewidth=0.5, color="#b0b8c1", alpha=0.7)

    for lbl in labels:
        widths = []
        for item in rows:
            widths.append(item["pcts"][lbl])

        ax.barh(
            y_pos,
            widths,
            left=lefts,
            height=0.58,
            label=display_labels[lbl],
            color=colors[lbl],
            edgecolor="#3c4048",
            linewidth=0.5,
            hatch=hatches[lbl],
        )

        for i in range(len(rows)):
            lefts[i] += widths[i]

    if split_y is not None:
        ax.axhline(split_y, color="#8d99ae", linestyle=":", linewidth=0.8)

    bypass_col_x = 112.0
    faults_col_x = 124.0
    header_y = -0.58

    ax.text(
        bypass_col_x,
        header_y,
        "Bypass",
        va="bottom",
        ha="right",
        fontsize=8.5,
        fontweight="bold",
        color="#2b2d42",
        clip_on=False,
    )
    ax.text(
        faults_col_x,
        header_y,
        "Faults",
        va="bottom",
        ha="right",
        fontsize=8.5,
        fontweight="bold",
        color="#6c757d",
        clip_on=False,
    )

    for i, item in enumerate(rows):
        bypass_pct = item["pcts"]["bypass"]
        total = item["total"]

        ax.text(
            bypass_col_x,
            y_pos[i],
            f"{bypass_pct:.1f}%",
            va="center",
            ha="right",
            fontsize=8.5,
            fontweight="bold",
            color=colors["bypass"],
            clip_on=False,
        )
        ax.text(
            faults_col_x,
            y_pos[i],
            f"{total:,}",
            va="center",
            ha="right",
            fontsize=8.5,
            color="#6c757d",
            clip_on=False,
        )

    ax.set_yticks(y_pos)
    ax.set_yticklabels(names)
    ax.invert_yaxis()

    ax.set_xlim(0, 100)
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.set_xticklabels(["0%", "20%", "40%", "60%", "80%", "100%"])
    ax.set_xlabel("Outcome distribution")

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#2b2d42")
    ax.spines["bottom"].set_color("#2b2d42")
    ax.tick_params(axis="y", length=0, pad=6)
    ax.tick_params(axis="x", direction="out", length=3.5, width=0.8, color="#2b2d42")

    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1.06),
        ncol=5,
        frameon=False,
        handlelength=1.2,
        handletextpad=0.45,
        columnspacing=1.0,
    )

    out_dir = os.path.dirname(output_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    plt.savefig(output_path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: python -m fisim.plot <csv_path> [csv_path2 ...]")
        sys.exit(1)

    rows = get_summary(sys.argv[1:])
    draw_outcomes(rows, "notes/v0_outcomes.png")
