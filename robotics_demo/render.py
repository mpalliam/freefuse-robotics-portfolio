"""Optional matplotlib renderer for the deterministic synthetic fixture output."""
import argparse
from pathlib import Path

from .fixtures import sample_frames


def render(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MultipleLocator
    from demo import run

    result = run()
    fig, (image, map_axis) = plt.subplots(1, 2, figsize=(12, 6), facecolor="#101c2c")
    fig.subplots_adjust(left=.07, right=.93, bottom=.23, top=.78, wspace=.35)
    fig.text(.07, .91, "Perception to policy | synthetic preview", color="white", fontsize=20, weight="bold")
    fig.text(.07, .86, "Four invented frames · camera-relative mapping · no robot execution", color="#b5c4d6", fontsize=11)
    palette = {"A": "#62b5ff", "B": "#ffbd66", "C": "#95a3b4"}
    for axis in (image, map_axis):
        axis.set_facecolor("#192a3e")
        axis.tick_params(colors="#c0cfde", labelsize=9)
        axis.grid(color="#344a60", alpha=.85, linewidth=.75)
        for spine in axis.spines.values():
            spine.set_color("#526d88")
        axis.xaxis.label.set_color("#deebf7")
        axis.yaxis.label.set_color("#deebf7")
    image.set_title("01  Synthetic image observations", color="white", loc="left", pad=12, fontsize=12)
    image.set_xlim(0, 640)
    image.set_ylim(480, 0)
    image.set_xlabel("u (pixels)")
    image.set_ylabel("v (pixels)")
    for row in sample_frames()[0]:
        u, v = row["pixel"]
        k = row["track_id"]
        image.scatter(u, v, s=105, color=palette[k], edgecolor="white", linewidth=.6, zorder=5)
        image.annotate(k, (u, v), xytext=(0, 12), textcoords="offset points",
                       color=palette[k], weight="bold", ha="center", fontsize=11)
    map_axis.set_title("02  Stable camera-relative tracks", color="white", loc="left", pad=12, fontsize=12)
    map_axis.set_xlim(-1.1, 1.1)
    map_axis.set_ylim(0, 2.7)
    map_axis.xaxis.set_major_locator(MultipleLocator(.5))
    map_axis.yaxis.set_major_locator(MultipleLocator(.5))
    map_axis.set_xlabel("Camera X (m)")
    map_axis.set_ylabel("Camera Z (m)")
    map_axis.scatter(0, .08, marker="^", s=90, color="#c0cfde", zorder=5)
    for track in result["stable_tracks"]:
        k = track["track_id"]
        x, _, z = track["xyz_m"]
        map_axis.plot([0, x], [.08, z], linestyle="--", color=palette[k], alpha=.55)
        map_axis.scatter(x, z, s=130, color=palette[k], edgecolor="white", linewidth=.7, zorder=5)
        map_axis.annotate(f"{k} · {track['hits']} hits", (x, z), xytext=(0, 13),
                          textcoords="offset points", color=palette[k], weight="bold", ha="center")
    fig.text(.07, .13, "2 stable tracks", color="#62b5ff", fontsize=13, weight="bold")
    fig.text(.30, .13, "1 tentative track", color="#b5c4d6", fontsize=13, weight="bold")
    fig.text(.55, .13, "2 rejected observations", color="#ffbd66", fontsize=13, weight="bold")
    fig.text(.07, .075, "A: blue block  •  B: amber cylinder  •  C: one-frame artifact (suppressed)", color="#b5c4d6", fontsize=11, weight="medium")
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="assets/synthetic-preview.png")
    args = parser.parse_args()
    render(Path(args.output))
