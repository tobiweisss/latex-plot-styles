import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pytest

import latex_plot_styles as lps

NO_TEX_CONFIG = lps.THESIS_CONFIG.model_copy(update={"use_tex": False, "font": "DejaVu Serif"})


@pytest.fixture(autouse=True)
def restore_rcparams():
    with matplotlib.rc_context():
        yield


def test_set_style_applies_config():
    lps.set_style(NO_TEX_CONFIG)
    rc = matplotlib.rcParams
    assert rc["text.usetex"] is False
    assert rc["font.family"] == ["serif"]
    assert rc["font.serif"] == ["DejaVu Serif"]
    assert rc["font.size"] == NO_TEX_CONFIG.font_size
    assert rc["axes.labelsize"] == NO_TEX_CONFIG.axes_labelsize
    assert rc["legend.fontsize"] == NO_TEX_CONFIG.legend_fontsize


def test_default_config_enables_usetex():
    lps.set_style()
    assert matplotlib.rcParams["text.usetex"] is True


def test_render_pdf(tmp_path):
    lps.set_style(NO_TEX_CONFIG)
    fig, ax = plt.subplots(figsize=lps.get_size(fraction=0.5))
    ax.plot([0, 1, 2], [0, 1, 4], label="data")
    ax.set_xlabel("x")
    ax.legend()
    out = tmp_path / "fig.pdf"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    assert out.stat().st_size > 0
