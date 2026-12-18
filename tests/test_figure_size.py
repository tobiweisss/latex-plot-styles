import pytest

import latex_plot_styles as lps

INCHES_PER_PT = 1 / 72.27
GOLDEN_RATIO = (5**0.5 - 1) / 2


def test_default_uses_thesis_width():
    width, height = lps.get_size()
    assert width == pytest.approx(lps.PRESETS["thesis"].width * INCHES_PER_PT)
    assert height == pytest.approx(width * GOLDEN_RATIO)


def test_fraction_scales_width():
    full_width, _ = lps.get_size()
    half_width, _ = lps.get_size(fraction=0.5)
    assert half_width == pytest.approx(full_width / 2)


def test_explicit_width_overrides_config():
    width, _ = lps.get_size(width=72.27)
    assert width == pytest.approx(1.0)


def test_subplots_scale_height():
    _, h_single = lps.get_size()
    _, h_tall = lps.get_size(subplots=(2, 1))
    _, h_wide = lps.get_size(subplots=(1, 2))
    assert h_tall == pytest.approx(2 * h_single)
    assert h_wide == pytest.approx(h_single / 2)


def test_height_capped_by_config():
    _, height = lps.get_size(subplots=(10, 1))
    assert height == pytest.approx(lps.PRESETS["thesis"].height * INCHES_PER_PT)


def test_no_width_and_no_config_raises():
    with pytest.raises(ValueError, match="width or config"):
        lps.get_size(config=None)
