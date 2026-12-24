import warnings

import matplotlib as mpl
import pytest
from conftest import render_pdf

import latex_plot_styles as lps
from latex_plot_styles.matplotlib_style import NOT_STYLE_SETTINGS

INCHES_PER_PT = 1 / 72.27
NO_TEX = lps.PRESETS["thesis"].model_copy(update={"use_tex": False, "font": "DejaVu Serif"})
TEX = lps.PRESETS["thesis"].model_copy(update={"use_tex": True})


# --- rc_params: the Style settings of a Config ---


def test_rc_params_contains_config():
    rc = lps.rc_params(NO_TEX)
    assert rc["text.usetex"] is False
    assert rc["font.family"] == ["serif"]
    assert rc["font.serif"][0] == "DejaVu Serif"
    assert rc["font.size"] == NO_TEX.font_size
    assert rc["axes.labelsize"] == NO_TEX.axes_labelsize
    assert rc["legend.fontsize"] == NO_TEX.legend_fontsize
    assert rc["axes.facecolor"] == "#EAEAF2"  # from the seaborn-v0_8 style sheet


def test_rc_params_is_complete_and_leaves_matplotlib_alone():
    before = dict(mpl.rcParams)
    rc = lps.rc_params(NO_TEX)
    assert dict(mpl.rcParams) == before
    assert set(rc) == set(mpl.rcParams) - NOT_STYLE_SETTINGS


def test_rc_params_ignores_earlier_settings():
    mpl.rcParams["hatch.linewidth"] = 7.0
    assert lps.rc_params(NO_TEX)["hatch.linewidth"] != 7.0


def test_rc_params_starts_from_matplotlibrc(monkeypatch):
    monkeypatch.setitem(mpl.rcParamsOrig, "hatch.linewidth", 7.0)  # as if set in the user's matplotlibrc
    assert lps.rc_params(NO_TEX)["hatch.linewidth"] == 7.0


def test_not_style_settings_match_matplotlib():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # matplotlib.style.core is deprecated since matplotlib 3.11
        core = pytest.importorskip("matplotlib.style.core")
    assert set(core.STYLE_BLACKLIST) == NOT_STYLE_SETTINGS


def test_rc_params_by_preset_name():
    assert lps.rc_params("acm", use_tex=True)["text.latex.preamble"] == lps.PRESETS["acm"].latex_preamble


def test_rc_params_with_latex_uses_font_name(fake_latex):
    rc = lps.rc_params(TEX)
    assert rc["text.usetex"] is True
    assert rc["font.serif"] == ["Palatino"]


def test_rc_params_without_latex_uses_fallback_fonts():
    rc = lps.rc_params("thesis", use_tex=False)
    assert rc["text.usetex"] is False
    assert rc["text.latex.preamble"] == ""
    assert rc["font.serif"][:2] == ["Palatino", "TeX Gyre Pagella"]
    assert "DejaVu Serif" in rc["font.serif"]
    assert rc["mathtext.fontset"] == "custom"
    assert rc["mathtext.cal"] == "cmsy10"
    assert rc["axes.formatter.use_mathtext"] is False


def test_computer_modern_fallback_uses_cm_math():
    rc = lps.rc_params("lncs", use_tex=False)
    assert rc["mathtext.fontset"] == "cm"
    assert rc["axes.formatter.use_mathtext"] is True


def test_use_tex_argument_skips_detection(no_latex):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert lps.rc_params("thesis", use_tex=True)["text.usetex"] is True


# --- use_tex="auto": the LaTeX fallback ---


def test_thesis_config_defaults_to_auto():
    assert lps.PRESETS["thesis"].use_tex == "auto"


def test_auto_uses_latex_when_available(fake_latex):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert lps.rc_params()["text.usetex"] is True


def test_auto_falls_back_without_latex(no_latex):
    with pytest.warns(UserWarning, match="LaTeX not found"):
        assert lps.rc_params()["text.usetex"] is False


@pytest.mark.parametrize("apply", [lps.rc_params, lps.set_style, lambda: lps.style().__enter__()])
def test_fallback_warning_points_at_caller(no_latex, apply):
    with pytest.warns(UserWarning, match="LaTeX not found") as record:
        apply()
    assert record[0].filename == __file__


def test_use_tex_true_without_latex_raises(no_latex):
    with pytest.raises(RuntimeError, match="requires a LaTeX installation"):
        lps.rc_params(TEX)


def test_use_tex_false_does_not_warn(no_latex):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        lps.rc_params(NO_TEX)


# --- set_style and style: applying a Config ---


def test_set_style_applies_rc_params():
    lps.set_style(NO_TEX)
    expected = lps.rc_params(NO_TEX)
    assert {key: value for key, value in mpl.rcParams.items() if key in expected} == expected


def test_set_style_discards_earlier_settings():
    mpl.rcParams["hatch.linewidth"] = 7.0
    lps.set_style(NO_TEX)
    assert mpl.rcParams["hatch.linewidth"] != 7.0


def test_switching_configs_leaves_nothing_behind():
    lps.set_style(NO_TEX.model_copy(update={"stylesheet_name": "ggplot", "line_styles": True}))
    lps.set_style(NO_TEX)
    expected = lps.rc_params(NO_TEX)
    assert {key: value for key, value in mpl.rcParams.items() if key in expected} == expected


def test_set_style_keeps_backend():
    backend = mpl.get_backend()
    lps.set_style(NO_TEX)
    assert mpl.get_backend() == backend


def test_set_style_unknown_preset_raises():
    with pytest.raises(ValueError, match="Unknown preset"):
        lps.set_style("nope")


def test_style_restores_rcparams():
    before = dict(mpl.rcParams)
    with lps.style(NO_TEX.model_copy(update={"line_styles": True})) as config:
        assert config.font == "DejaVu Serif"
        assert mpl.rcParams["font.size"] == NO_TEX.font_size
        assert "linestyle" in mpl.rcParams["axes.prop_cycle"].keys
    assert dict(mpl.rcParams) == before


def test_style_restores_rcparams_after_error():
    before = dict(mpl.rcParams)
    with pytest.raises(RuntimeError, match="boom"), lps.style(NO_TEX):
        raise RuntimeError("boom")
    assert dict(mpl.rcParams) == before


def test_style_accepts_preset_name(fake_latex):
    with lps.style("ieee") as config:
        assert config is lps.PRESETS["ieee"]


# --- the Active Config ---


def test_active_config_defaults_to_thesis():
    fig, _ = lps.subplots()
    assert tuple(fig.get_size_inches()) == pytest.approx(lps.get_size("thesis"))


def test_set_style_sets_active_config():
    lps.set_style(lps.PRESETS["ieee"].model_copy(update={"use_tex": False}))
    fig, _ = lps.subplots()
    assert fig.get_size_inches()[0] == pytest.approx(252 * INCHES_PER_PT)


def test_style_block_restores_active_config():
    ieee = lps.PRESETS["ieee"].model_copy(update={"use_tex": False})
    lps.set_style(ieee)
    with lps.style(ieee.model_copy(update={"column_width": 100.0})):
        fig, _ = lps.subplots()
        assert fig.get_size_inches()[0] == pytest.approx(100 * INCHES_PER_PT)
        lps.set_style(NO_TEX)  # also undone when the block ends
    fig, _ = lps.subplots()
    assert fig.get_size_inches()[0] == pytest.approx(252 * INCHES_PER_PT)


def test_active_config_is_shared_with_threads():
    from concurrent.futures import ThreadPoolExecutor

    lps.set_style(lps.PRESETS["ieee"].model_copy(update={"use_tex": False}))
    with ThreadPoolExecutor(1) as pool:
        width = pool.submit(lambda: lps.subplots()[0].get_size_inches()[0]).result()
    assert width == pytest.approx(252 * INCHES_PER_PT)


# --- rendering ---


def test_render_pdf_without_latex(no_latex, tmp_path):
    with pytest.warns(UserWarning, match="LaTeX not found"):
        lps.set_style()
    render_pdf(tmp_path / "fig.pdf")


def test_render_pdf_with_latex(real_latex, tmp_path):
    lps.set_style(TEX)
    render_pdf(tmp_path / "fig.pdf")
