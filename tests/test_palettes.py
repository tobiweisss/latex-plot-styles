import matplotlib.pyplot as plt
import pytest
import seaborn as sns
from conftest import render_pdf

import latex_plot_styles as lps

NO_TEX = lps.PRESETS["thesis"].model_copy(update={"use_tex": False, "font": "DejaVu Serif"})


def cycle_of(key):
    return plt.rcParams["axes.prop_cycle"].by_key()[key]


@pytest.mark.parametrize("name", list(lps.PALETTES))
def test_named_palette_sets_color_cycle(name):
    lps.set_style(NO_TEX.model_copy(update={"color_palette": name}))
    assert cycle_of("color") == list(lps.PALETTES[name])


def test_seaborn_palette_name_still_works():
    lps.set_style(NO_TEX.model_copy(update={"color_palette": "deep"}))
    assert cycle_of("color") == sns.color_palette("deep").as_hex()


def test_color_list_palette():
    lps.set_style(NO_TEX.model_copy(update={"color_palette": ["#000000", "red"]}))
    assert cycle_of("color") == ["#000000", "#ff0000"]


def test_unknown_palette_raises():
    with pytest.raises(ValueError, match="not a valid palette name"):
        lps.set_style(NO_TEX.model_copy(update={"color_palette": "nope"}))


def test_line_styles_off_by_default():
    lps.set_style(NO_TEX)
    assert "linestyle" not in plt.rcParams["axes.prop_cycle"].keys


def test_line_styles_cycle_with_colors():
    lps.set_style(NO_TEX.model_copy(update={"color_palette": "okabe-ito", "line_styles": True}))
    styles = cycle_of("linestyle")
    assert len(styles) == len(lps.PALETTES["okabe-ito"])
    assert styles[:4] == ["-", "--", ":", "-."]


def test_switching_config_resets_line_styles():
    lps.set_style(NO_TEX.model_copy(update={"line_styles": True}))
    lps.set_style(NO_TEX)
    assert "linestyle" not in plt.rcParams["axes.prop_cycle"].keys


def test_render_with_line_styles(tmp_path):
    config = NO_TEX.model_copy(update={"color_palette": "tol-bright", "line_styles": True})
    render_pdf(tmp_path / "plot.pdf", config)
