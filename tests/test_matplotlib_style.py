import warnings

import matplotlib
import pytest
from conftest import render_pdf

import latex_plot_styles as lps

NO_TEX_CONFIG = lps.PRESETS["thesis"].model_copy(update={"use_tex": False, "font": "DejaVu Serif"})
TEX_CONFIG = lps.PRESETS["thesis"].model_copy(update={"use_tex": True})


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
    assert lps.PRESETS["thesis"].use_tex == "auto"


def test_auto_uses_latex_when_available(fake_latex):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        lps.set_style()
    assert matplotlib.rcParams["text.usetex"] is True
    assert matplotlib.rcParams["font.serif"] == ["Palatino"]


def test_auto_falls_back_without_latex(no_latex):
    with pytest.warns(UserWarning, match="LaTeX not found"):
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
