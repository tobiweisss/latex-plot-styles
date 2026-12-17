import os
import warnings

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pytest

import latex_plot_styles as lps
from latex_plot_styles import latex

NO_TEX_CONFIG = lps.THESIS_CONFIG.model_copy(update={"use_tex": False, "font": "DejaVu Serif"})
TEX_CONFIG = lps.THESIS_CONFIG.model_copy(update={"use_tex": True})
# Set in the CI job that installs LaTeX, so LaTeX tests fail instead of being skipped there.
REQUIRE_LATEX = os.environ.get("LPS_REQUIRE_LATEX") == "1"


@pytest.fixture(autouse=True)
def restore_rcparams():
    with matplotlib.rc_context():
        yield


@pytest.fixture(autouse=True)
def clear_latex_cache():
    latex.missing_latex_requirements.cache_clear()
    yield
    latex.missing_latex_requirements.cache_clear()


@pytest.fixture
def no_latex(monkeypatch):
    monkeypatch.setattr(latex.shutil, "which", lambda _: None)


@pytest.fixture
def fake_latex(monkeypatch):
    monkeypatch.setattr(latex.shutil, "which", lambda exe: f"/usr/bin/{exe}")
    monkeypatch.setattr(latex, "_find_tex_files", lambda names: set(names))


@pytest.fixture
def real_latex():
    missing = latex.missing_latex_requirements(TEX_CONFIG.font)
    if missing:
        if REQUIRE_LATEX:
            pytest.fail(f"LaTeX required but missing: {missing}")
        pytest.skip("LaTeX not installed")


def render_pdf(path):
    fig, ax = plt.subplots(figsize=lps.get_size(fraction=0.5))
    ax.plot([0, 1, 2], [0, 1, 4], label=r"$\alpha^2$")
    ax.set_xlabel(r"time $t$ in s")
    ax.legend()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    assert path.stat().st_size > 0


def test_set_style_applies_config():
    lps.set_style(NO_TEX_CONFIG)
    rc = matplotlib.rcParams
    assert rc["text.usetex"] is False
    assert rc["font.family"] == ["serif"]
    assert rc["font.serif"][0] == "DejaVu Serif"
    assert rc["font.size"] == NO_TEX_CONFIG.font_size
    assert rc["axes.labelsize"] == NO_TEX_CONFIG.axes_labelsize
    assert rc["legend.fontsize"] == NO_TEX_CONFIG.legend_fontsize


def test_thesis_config_defaults_to_auto():
    assert lps.THESIS_CONFIG.use_tex == "auto"


def test_auto_uses_latex_when_available(fake_latex):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        lps.set_style()
    assert matplotlib.rcParams["text.usetex"] is True
    assert matplotlib.rcParams["font.serif"] == ["Palatino"]


def test_auto_falls_back_without_latex(no_latex):
    with pytest.warns(UserWarning, match="LaTeX not found or incomplete"):
        lps.set_style()
    rc = matplotlib.rcParams
    assert rc["text.usetex"] is False
    assert rc["font.serif"][:2] == ["Palatino", "TeX Gyre Pagella"]
    assert "DejaVu Serif" in rc["font.serif"]
    assert rc["mathtext.fontset"] == "custom"
    assert rc["mathtext.cal"] == "cmsy10"


def test_use_tex_true_without_latex_raises(no_latex):
    with pytest.raises(RuntimeError, match="requires a LaTeX installation"):
        lps.set_style(TEX_CONFIG)


def test_use_tex_false_does_not_warn(no_latex):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        lps.set_style(NO_TEX_CONFIG)


def test_render_pdf_without_latex(no_latex, tmp_path):
    with pytest.warns(UserWarning, match="LaTeX not found"):
        lps.set_style()
    render_pdf(tmp_path / "fig.pdf")


def test_render_pdf_with_latex(real_latex, tmp_path):
    lps.set_style(TEX_CONFIG)
    render_pdf(tmp_path / "fig.pdf")


def test_auto_falls_back_with_missing_package(monkeypatch):
    monkeypatch.setattr(latex.shutil, "which", lambda exe: f"/usr/bin/{exe}")
    monkeypatch.setattr(latex, "_find_tex_files", lambda names: set(names) - {"mathpazo.sty"})
    with pytest.warns(UserWarning, match=r"mathpazo\.sty"):
        lps.set_style()
    assert matplotlib.rcParams["text.usetex"] is False
