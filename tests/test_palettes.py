import pytest
import seaborn as sns
from conftest import render_pdf

import latex_plot_styles as lps

NO_TEX = lps.PRESETS["thesis"].model_copy(update={"use_tex": False, "font": "DejaVu Serif"})


def cycle(**update):
    return lps.rc_params(NO_TEX.model_copy(update=update))["axes.prop_cycle"]


def cycle_of(key, **update):
    return cycle(**update).by_key()[key]


@pytest.mark.parametrize("name", list(lps.PALETTES))
def test_named_palette_sets_color_cycle(name):
    assert cycle_of("color", color_palette=name) == list(lps.PALETTES[name])


def test_seaborn_palette_name_still_works():
    assert cycle_of("color", color_palette="deep") == sns.color_palette("deep").as_hex()


def test_color_list_palette():
    assert cycle_of("color", color_palette=["#000000", "red"]) == ["#000000", "#ff0000"]


def test_unknown_palette_raises():
    with pytest.raises(ValueError, match="not a valid palette name"):
        cycle(color_palette="nope")


def test_line_styles_off_by_default():
    assert "linestyle" not in cycle().keys


def test_line_styles_cycle_with_colors():
    styles = cycle_of("linestyle", color_palette="okabe-ito", line_styles=True)
    assert len(styles) == len(lps.PALETTES["okabe-ito"])
    assert styles[:4] == ["-", "--", ":", "-."]


def test_render_with_line_styles(tmp_path):
    config = NO_TEX.model_copy(update={"color_palette": "tol-bright", "line_styles": True})
    render_pdf(tmp_path / "plot.pdf", config)
