from importlib.metadata import version

import latex_plot_styles as lps


def test_version_matches_metadata():
    assert lps.__version__ == version("latex_plot_styles")
