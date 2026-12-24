import matplotlib.pyplot as plt
import pytest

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
