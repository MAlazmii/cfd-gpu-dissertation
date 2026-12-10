"""Render the speedup figures from the published MI210 timing CSV."""

import argparse
from pathlib import Path
from statistics import mean

from plot_results import BACKENDS, SCALES, grouped, plt


def timing_ratios():
    runs = grouped(
        "mi210-timings.csv", ("implementation", "scale"), "seconds_per_iteration",
        [(key, str(scale)) for key in BACKENDS for scale in SCALES], 5,
    )
    sizes = [32 * scale for scale in SCALES]
    ratios = [mean(runs["openmp", str(scale)]) / mean(runs["hip", str(scale)]) for scale in SCALES]
    return sizes, ratios


def wide_chart(output, sizes, ratios):
    paper, ink, slate, teal = "#ffffff", "#182a36", "#405662", "#00666a"
    fig = plt.figure(figsize=(10, 5.4), dpi=100, facecolor=paper)
    fig.text(.08, .845, "GPU stencil speedup", color=ink, size=34, weight="bold")
    fig.text(.081, .765, "HIP vs OpenMP target offload · AMD MI210", color=slate, size=17)
    ax = fig.add_axes([.105, .172, .82, .488], facecolor=paper)
    ax.set_ylim(.86, 2.28)
    ax.set_xlim(300, 19450)
    ax.set_yticks([1, 1.5, 2], ["1.0×", "1.5×", "2.0×"])
    ticks = [sizes[i] for i in (0, 2, 4, 6)]
    ax.set_xticks(ticks, [f"{size:,}" for size in ticks])
    ax.tick_params(axis="both", colors=slate, labelsize=14, length=0, pad=9)
    ax.grid(axis="y", color="#c6d3d8", linewidth=1.1)
    ax.set_axisbelow(True)
    ax.spines[:].set_visible(False)
    ax.axhline(1, color="#7e939b", linewidth=1.1, linestyle="--")
    ax.plot(sizes, ratios, "o-", color=teal, linewidth=3.0, markersize=8)
    for i, offset in [(0, (12, 10)), (-1, (-9, 20))]:
        ax.annotate(f"{ratios[i]:.2f}×", (sizes[i], ratios[i]), xytext=offset,
                    textcoords="offset points", ha="left" if i == 0 else "right",
                    va="center", color=teal, size=19, weight="bold")
    fig.text(.515, .048, "Grid side in cells · five repeats per implementation and size",
             ha="center", color=slate, size=13)
    fig.savefig(output / "mi210-speedup.png")
    plt.close(fig)


def phone_chart(output, sizes, ratios):
    fig = plt.figure(figsize=(7.2, 5.3), dpi=100, facecolor="#ffffff")
    ink, muted, accent = "#192936", "#455963", "#00696c"
    fig.text(.057, .874, "HIP stencil speedup", size=32, color=ink, weight="bold")
    fig.text(.059, .801, "AMD MI210 · OpenMP time ÷ HIP time", size=19, color=muted)
    chart = fig.add_axes([.145, .205, .787, .503])
    chart.plot(sizes, ratios, "o-", linewidth=3.0, color=accent, markersize=7)
    chart.set(xlim=(300, 19450), ylim=(.89, 2.26),
              xticks=[sizes[0], sizes[4], sizes[-1]], yticks=[1, 1.5, 2])
    chart.set_xticklabels([f"{sizes[i]:,}" for i in (0, 4, -1)])
    chart.set_yticklabels(["1.0×", "1.5×", "2.0×"])
    chart.tick_params(length=0, labelsize=16, labelcolor=muted, pad=7)
    chart.grid(axis="y", color="#d6dfe1", linewidth=1.2)
    chart.axhline(1, color="#7d9295", linewidth=1.2, linestyle="--", zorder=1.5)
    chart.set_axisbelow(True)
    chart.spines[:].set_visible(False)
    chart.annotate(f"{ratios[0]:.2f}×", (sizes[0], ratios[0]), xytext=(13, 10),
                   textcoords="offset points", color=accent, size=23, weight="bold")
    chart.annotate(f"{ratios[-1]:.2f}×", (sizes[-1], ratios[-1]), xytext=(0, 20),
                   textcoords="offset points", ha="right", color=accent, size=23, weight="bold")
    fig.text(.54, .057, "Grid side (cells)", size=17, color=muted, ha="center")
    fig.savefig(output / "mi210-speedup-mobile.png", pil_kwargs={"optimize": True})
    plt.close(fig)


def compact_chart(output, sizes, ratios):
    paper, ink, muted, teal = "#f5f7f5", "#183137", "#43595c", "#08746d"
    fig = plt.figure(figsize=(8, 6), dpi=100, facecolor=paper)
    fig.text(.08, .881, "HIP stencil speedup", color=ink, size=28, weight="bold")
    fig.text(.08, .813, "AMD MI210 · mean OpenMP time ÷ mean HIP time", color=muted, size=16)
    ax = fig.add_axes([.145, .16, .775, .566], facecolor=paper)
    ax.set(xlim=(350, 19400), ylim=(.84, 2.20))
    ticks = [sizes[0], sizes[4], sizes[-1]]
    ax.set_xticks(ticks, [f"{side:,}" for side in ticks])
    ax.set_yticks([1, 1.5, 2], ["1.0×", "1.5×", "2.0×"])
    ax.tick_params(colors=muted, labelsize=16, length=0, pad=8)
    ax.spines[:].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#d2ddda", linewidth=1)
    ax.axhline(1, color="#718783", linewidth=1.1, linestyle="--")
    ax.plot(sizes, ratios, "o-", color=teal, linewidth=2.8, markersize=7)
    for i, dx, alignment in [(0, 10, "left"), (-1, 0, "right")]:
        ax.annotate(f"{ratios[i]:.2f}×", (sizes[i], ratios[i]), xytext=(dx, 13),
                    textcoords="offset points", ha=alignment, color=teal, size=22,
                    weight="bold")
    fig.text(.532, .059, "Grid side (cells)", ha="center", color=ink, size=17)
    fig.savefig(output / "mi210-readme.png", pil_kwargs={"optimize": True})
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory for the speedup PNGs")
    output = parser.parse_args().output
    sizes, ratios = timing_ratios()
    plt.rcdefaults()
    output.mkdir()
    wide_chart(output, sizes, ratios)
    phone_chart(output, sizes, ratios)
    compact_chart(output, sizes, ratios)


if __name__ == "__main__":
    main()
