import warnings

import matplotlib
import pytest
from conftest import render_pdf

import latex_plot_styles as lps
from latex_plot_styles.configs import resolve_config

INCHES_PER_PT = 1 / 72.27
TWO_COLUMN_PRESETS = ["ieee", "acm", "elsevier-3p-twocolumn", "elsevier-5p"]


@pytest.mark.parametrize("name", lps.PRESETS)
def test_preset_dimensions_are_consistent(name):
    config = lps.PRESETS[name]
    assert config.width > 0
    assert config.height > 0
    if config.column_width is not None:
        assert config.column_width < config.width


def test_two_column_presets_have_column_width():
    assert {name for name, c in lps.PRESETS.items() if c.column_width is not None} == set(TWO_COLUMN_PRESETS)


def test_thesis_config_is_deprecated_alias():
    with pytest.warns(DeprecationWarning, match="THESIS_CONFIG is deprecated"):
        assert lps.THESIS_CONFIG is lps.PRESETS["thesis"]


def test_config_needs_only_dimensions():
    config = lps.Config(width=300, height=500)
    assert config.use_tex == "auto"
    assert config.font == "Computer Modern Roman"
    assert config.latex_preamble == ""


def test_resolve_config():
    custom = lps.Config(width=300, height=500)
    assert resolve_config(custom) is custom
    assert resolve_config("ieee") is lps.PRESETS["ieee"]
    with pytest.raises(ValueError, match=r"Unknown preset 'nope'\. Available presets: thesis, .*ieee"):
        resolve_config("nope")


def test_get_size_column_and_text_span():
    column_width, _ = lps.get_size("ieee")
    text_width, _ = lps.get_size("ieee", span="text")
    assert column_width == pytest.approx(252.0 * INCHES_PER_PT)
    assert text_width == pytest.approx(516.0 * INCHES_PER_PT)


def test_get_size_span_irrelevant_for_one_column():
    assert lps.get_size("lncs") == lps.get_size("lncs", span="text")


def test_get_size_unknown_preset_raises():
    with pytest.raises(ValueError, match="Unknown preset"):
        lps.get_size("nope")


def test_set_style_unknown_preset_raises():
    with pytest.raises(ValueError, match="Unknown preset"):
        lps.set_style("nope")


def test_set_style_by_name_uses_preamble(fake_latex):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        lps.set_style("acm")
    assert matplotlib.rcParams["text.usetex"] is True
    assert "libertine" in matplotlib.rcParams["text.latex.preamble"]


def test_preamble_not_used_without_latex(no_latex):
    with pytest.warns(UserWarning, match="LaTeX not found"):
        lps.set_style("acm")
    assert matplotlib.rcParams["text.latex.preamble"] == ""


def test_switching_presets_resets_previous_settings(fake_latex):
    lps.set_style("acm")
    lps.set_style("ieee")
    assert matplotlib.rcParams["text.latex.preamble"] == ""


def test_computer_modern_fallback_uses_cm_math(no_latex):
    with pytest.warns(UserWarning, match="LaTeX not found"):
        lps.set_style("lncs")
    assert matplotlib.rcParams["mathtext.fontset"] == "cm"
    assert matplotlib.rcParams["axes.formatter.use_mathtext"] is True
    with pytest.warns(UserWarning, match="LaTeX not found"):
        lps.set_style("thesis")
    assert matplotlib.rcParams["axes.formatter.use_mathtext"] is False


@pytest.mark.parametrize("name", lps.PRESETS)
def test_render_preset_without_latex(no_latex, name, tmp_path):
    with pytest.warns(UserWarning, match="LaTeX not found"):
        lps.set_style(name)
    render_pdf(tmp_path / f"{name}.pdf", name)


@pytest.mark.parametrize("name", lps.PRESETS)
def test_render_preset_with_latex(real_latex, name, tmp_path):
    lps.set_style(lps.PRESETS[name].model_copy(update={"use_tex": True}))
    render_pdf(tmp_path / f"{name}.pdf", name)
