"""Generate the README images. Needs a LaTeX installation: ``uv run python docs/generate_images.py``."""

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

import latex_plot_styles as lps

OUT = Path(__file__).parent / "images"
DPI = 300
# No matplotlib version in the PNGs, so regenerated images only change with their content.
PNG_METADATA = {"Software": None}


def example_plot(ax: plt.Axes) -> None:
    """Plot the same example data on ``ax``."""
    t = np.linspace(0, 4 * np.pi, 200)
    for i, (label, phase) in enumerate([(r"$\sin(t)$", 0), (r"$\sin(t - \pi/4)$", np.pi / 4), (r"$e^{-t/8}$", None)]):
        y = np.exp(-t / 8) if phase is None else np.sin(t - phase) * np.exp(-t / 10 * i)
        ax.plot(t, y, label=label)
    ax.set_xlabel(r"time $t$ in s")
    ax.set_ylabel(r"amplitude $A$")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1), ncol=3, frameon=False)


def comparison() -> None:
    """Default matplotlib figure scaled into an IEEE column vs. a figure made for that column."""
    column_in = lps.get_size("ieee")[0]
    images = []
    with mpl.rc_context():
        mpl.rcdefaults()
        fig, ax = plt.subplots()  # 6.4 x 4.8 in, later scaled down to the column width by \includegraphics
        example_plot(ax)
        fig.tight_layout()
        fig.savefig(OUT / "_plain.png", dpi=DPI * column_in / fig.get_size_inches()[0])
        plt.close(fig)
    images.append(("plain matplotlib, scaled to the column width", OUT / "_plain.png"))
    with lps.style(lps.PRESETS["ieee"].model_copy(update={"use_tex": True})):
        fig, ax = lps.subplots()
        example_plot(ax)
        fig.tight_layout()
        fig.savefig(OUT / "_lps.png", dpi=DPI)
        plt.close(fig)
    images.append((r'with \texttt{lps.style("ieee")}', OUT / "_lps.png"))

    with lps.style(lps.PRESETS["article"].model_copy(update={"use_tex": True, "font_size": 10})):
        fig, axes = plt.subplots(1, 2, figsize=(7.5, 2.9), dpi=DPI / 2)
        for ax, (title, path) in zip(axes, images, strict=True):
            ax.imshow(plt.imread(path))
            ax.set_anchor("N")  # top-align both images, so the titles line up
            ax.set_title(title, fontsize=10)
            ax.set_xticks([])
            ax.set_yticks([])
            for spine in ax.spines.values():
                spine.set_edgecolor("0.8")
        fig.tight_layout()
        fig.savefig(OUT / "comparison.png", metadata=PNG_METADATA)
        plt.close(fig)
    for _, path in images:
        path.unlink()


def palettes() -> None:
    """Swatches and line styles of all palettes."""
    with lps.style(lps.PRESETS["article"].model_copy(update={"use_tex": True})):
        fig, ax = plt.subplots(figsize=(6, 0.42 * len(lps.PALETTES)))
        for row, (name, colors) in enumerate(lps.PALETTES.items()):
            y = len(lps.PALETTES) - 1 - row
            for i, color in enumerate(colors):
                ax.add_patch(Rectangle((i, y + 0.15), 0.9, 0.7, color=color))
            ax.text(-0.3, y + 0.5, rf"\texttt{{{name}}}", ha="right", va="center")
        ax.set_xlim(-3.6, max(len(c) for c in lps.PALETTES.values()))
        ax.set_ylim(0, len(lps.PALETTES))
        ax.axis("off")
        fig.savefig(OUT / "palettes.png", dpi=DPI / 1.5, bbox_inches="tight", metadata=PNG_METADATA)
        plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    comparison()
    palettes()
