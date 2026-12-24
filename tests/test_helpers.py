import re
import warnings

import matplotlib.pyplot as plt
import pytest
from matplotlib.layout_engine import ConstrainedLayoutEngine

import latex_plot_styles as lps

INCHES_PER_PT = 1 / 72.27
NO_TEX = lps.PRESETS["ieee"].model_copy(update={"use_tex": False, "font": "DejaVu Serif"})


def test_subplots_config_keyword_overrides_style():
    with lps.style(NO_TEX):
        fig, _ = lps.subplots(config="thesis")
    assert tuple(fig.get_size_inches()) == pytest.approx(lps.get_size("thesis"))


def test_subplots_passes_size_options_and_kwargs():
    with lps.style(NO_TEX):
        fig, axes = lps.subplots(2, 3, span="text", fraction=0.5, sharex=True)
    assert axes.shape == (2, 3)
    assert tuple(fig.get_size_inches()) == pytest.approx(
        lps.get_size(NO_TEX, fraction=0.5, nrows=2, ncols=3, span="text")
    )
    assert axes[0, 0].get_shared_x_axes().joined(axes[0, 0], axes[1, 2])


def test_subplots_passes_aspect():
    fig, _ = lps.subplots(config=NO_TEX, aspect=1)
    width, height = fig.get_size_inches()
    assert height == pytest.approx(width)


def test_box_aspect_gives_square_axes_with_constrained_layout():
    # The README recommends this for heatmaps: aspect shapes the figure, set_box_aspect the axes.
    with lps.style(NO_TEX):
        fig, ax = lps.subplots(aspect=1)
        ax.imshow([[0, 1], [1, 0]])
        ax.set(xlabel="predicted", ylabel="true")
        ax.set_box_aspect(1)
        fig.canvas.draw()
    box = ax.get_position()
    width, height = fig.get_size_inches()
    assert box.width * width == pytest.approx(box.height * height)


def plot(config=NO_TEX):
    fig, ax = lps.subplots(config=config)
    ax.plot([0, 1], [0, 1], label="line")
    ax.set_xlabel("x")
    ax.legend()
    return fig


@pytest.mark.parametrize("suffix", ["pdf", "svg"])
def test_savefig_is_reproducible(tmp_path, suffix):
    with lps.style(NO_TEX):
        (tmp_path / "a").mkdir()
        (tmp_path / "b").mkdir()
        lps.savefig(tmp_path / "a" / f"plot.{suffix}", plot())
        lps.savefig(tmp_path / "b" / f"plot.{suffix}", plot())
    assert (tmp_path / "a" / f"plot.{suffix}").read_bytes() == (tmp_path / "b" / f"plot.{suffix}").read_bytes()


def test_plain_savefig_is_not_reproducible(tmp_path):
    # Guards the test above: without our defaults, matplotlib writes the current date.
    plot().savefig(tmp_path / "a.pdf")
    assert b"/CreationDate" in (tmp_path / "a.pdf").read_bytes()
    lps.savefig(tmp_path / "b.pdf", plot())
    assert b"/CreationDate" not in (tmp_path / "b.pdf").read_bytes()


def test_savefig_uses_current_figure(tmp_path):
    plot()
    lps.savefig(tmp_path / "plot.png")
    assert (tmp_path / "plot.png").stat().st_size > 0


def test_savefig_keeps_user_metadata(tmp_path):
    lps.savefig(tmp_path / "plot.pdf", plot(), metadata={"Title": "my plot"})
    data = (tmp_path / "plot.pdf").read_bytes()
    assert b"my plot" in data
    assert b"/CreationDate" not in data


def test_savefig_format_keyword(tmp_path):
    lps.savefig(tmp_path / "plot", plot(), format="pdf")
    assert (tmp_path / "plot").read_bytes().startswith(b"%PDF")


def test_savefig_bbox_inches_can_be_overridden(tmp_path):
    fig = plot()
    lps.savefig(tmp_path / "tight.png", fig, dpi=50)
    lps.savefig(tmp_path / "full.png", fig, dpi=50, bbox_inches=None)
    height, width = plt.imread(tmp_path / "full.png").shape[:2]
    assert (width, height) == pytest.approx(tuple(fig.get_size_inches() * 50), abs=1)
    assert plt.imread(tmp_path / "tight.png").shape[:2] != (height, width)


# --- exact size: saved figures have the size of get_size ---


def pdf_size_inches(path):
    """Return the page size of a one-page PDF in inches."""
    match = re.search(rb"/MediaBox \[([^\]]+)\]", path.read_bytes())
    assert match is not None
    box = match.group(1).split()
    return (float(box[2]) - float(box[0])) / 72, (float(box[3]) - float(box[1])) / 72


def labeled_plot(nrows=1, ncols=1, **kwargs):
    fig, _ = lps.subplots(nrows, ncols, **kwargs)
    for ax in fig.axes:
        ax.plot([0, 10_000], [0, 100_000])
        ax.set(xlabel=r"time $t$ in s", ylabel="packets", title="title")
    return fig


def test_style_uses_constrained_layout():
    rc = lps.rc_params(NO_TEX)
    assert rc["figure.constrained_layout.use"] is True
    assert 0 < rc["figure.constrained_layout.w_pad"] == rc["figure.constrained_layout.h_pad"] <= 2 * INCHES_PER_PT


@pytest.mark.parametrize(("nrows", "ncols", "span"), [(1, 1, "column"), (1, 1, "text"), (2, 2, "column")])
def test_savefig_keeps_exact_size(tmp_path, nrows, ncols, span):
    with lps.style(NO_TEX):
        fig = labeled_plot(nrows, ncols, span=span)
        lps.savefig(tmp_path / "plot.pdf", fig)
    expected = lps.get_size(NO_TEX, nrows=nrows, ncols=ncols, span=span)
    assert pdf_size_inches(tmp_path / "plot.pdf") == pytest.approx(expected)


@pytest.mark.parametrize(("nrows", "ncols"), [(1, 1), (2, 2)])
def test_constrained_layout_does_not_clip_labels(nrows, ncols):
    with lps.style(NO_TEX):
        fig = labeled_plot(nrows, ncols)
        fig.canvas.draw()
        content = fig.get_tightbbox()
    width, height = fig.get_size_inches()
    assert content.x0 >= 0
    assert content.y0 >= 0
    assert content.x1 <= width
    assert content.y1 <= height


def test_savefig_ignores_tight_bbox_from_matplotlibrc(tmp_path):
    with lps.style(NO_TEX):
        plt.rcParams["savefig.bbox"] = "tight"
        fig = labeled_plot()
        lps.savefig(tmp_path / "plot.pdf", fig)
    assert pdf_size_inches(tmp_path / "plot.pdf") == pytest.approx(tuple(fig.get_size_inches()))


@pytest.mark.parametrize(
    "make_figure",
    [
        pytest.param(lambda: plt.subplots(figsize=lps.get_size(NO_TEX), layout="none")[0], id="layout-none"),
        pytest.param(lambda: plt.figure(figsize=lps.get_size(NO_TEX), layout="none"), id="figure-layout-none"),
        pytest.param(lambda: labeled_plot().tight_layout() or plt.gcf(), id="tight_layout"),
    ],
)
def test_savefig_crops_figures_without_layout_engine(tmp_path, make_figure):
    with lps.style(NO_TEX), warnings.catch_warnings():
        warnings.simplefilter("ignore")  # tight_layout() on a constrained layout figure warns
        fig = make_figure()
        if isinstance(fig.get_layout_engine(), ConstrainedLayoutEngine):
            pytest.skip("this matplotlib version keeps constrained layout after tight_layout()")
        fig.gca().set_ylabel("packets")
        lps.savefig(tmp_path / "plot.pdf", fig)
    assert pdf_size_inches(tmp_path / "plot.pdf") != pytest.approx(tuple(fig.get_size_inches()))
