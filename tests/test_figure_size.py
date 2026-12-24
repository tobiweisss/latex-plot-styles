import warnings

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


def test_explicit_width_ignores_config_span_and_height_limit():
    width, height = lps.get_size("ieee", width=72.27, span="text", nrows=100)
    assert width == pytest.approx(1.0)
    assert height == pytest.approx(100 * GOLDEN_RATIO)


def test_subplots_scale_height():
    _, h_single = lps.get_size()
    _, h_tall = lps.get_size(nrows=2)
    _, h_wide = lps.get_size(ncols=2)
    assert h_tall == pytest.approx(2 * h_single)
    assert h_wide == pytest.approx(h_single / 2)


def test_height_capped_by_config_warns():
    with pytest.warns(UserWarning, match="flatter than aspect") as record:
        _, height = lps.get_size(nrows=10)
    assert height == pytest.approx(lps.PRESETS["thesis"].height * INCHES_PER_PT)
    assert record[0].filename == __file__


def test_capped_subplots_warning_points_at_caller():
    with pytest.warns(UserWarning, match="flatter than aspect") as record:
        lps.subplots(4, 1, config="thesis")
    assert record[0].filename == __file__


@pytest.mark.parametrize(
    "kwargs",
    [{}, {"nrows": 2}, {"aspect": 1}, {"width": 72.27, "nrows": 100}],
    ids=["default", "rows", "square", "width"],
)
def test_no_warning_below_height_limit(kwargs):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        lps.get_size(**kwargs)


@pytest.mark.parametrize("aspect", [1, 0.3, 1.5])
def test_aspect_sets_height_per_subplot(aspect):
    width, height = lps.get_size("ieee", aspect=aspect)
    assert height == pytest.approx(width * aspect)
    _, grid_height = lps.get_size("ieee", aspect=aspect, nrows=2, ncols=3)
    assert grid_height == pytest.approx(width * aspect * 2 / 3)


@pytest.mark.parametrize("aspect", [0, -1])
def test_aspect_must_be_positive(aspect):
    with pytest.raises(ValueError, match="aspect must be positive"):
        lps.get_size(aspect=aspect)


def test_no_width_and_no_config_raises():
    with pytest.raises(ValueError, match="width or config"):
        lps.get_size(config=None)


def test_subplots_tuple_is_deprecated():
    with pytest.warns(DeprecationWarning, match="use get_size\\(nrows=rows, ncols=cols\\)") as record:
        size = lps.get_size(subplots=(2, 3))
    assert size == lps.get_size(nrows=2, ncols=3)
    assert record[0].filename == __file__


def test_subplots_tuple_and_nrows_conflict():
    with pytest.raises(TypeError, match="either subplots or nrows/ncols"):
        lps.get_size(subplots=(2, 1), nrows=2)
