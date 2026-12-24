"""Matplotlib styles and figure sizes for publication-ready plots in LaTeX documents."""

import warnings
from importlib.metadata import version
from typing import Any

from .configs import PRESETS, Config
from .figure_size import get_size
from .helpers import savefig, subplots
from .latex import latex_available
from .matplotlib_style import rc_params, set_style, style
from .palettes import PALETTES

__version__ = version("latex_plot_styles")

__all__ = [
    "PALETTES",
    "PRESETS",
    "Config",
    "get_size",
    "latex_available",
    "rc_params",
    "savefig",
    "set_style",
    "style",
    "subplots",
]


def __getattr__(name: str) -> Any:  # noqa: ANN401
    if name == "THESIS_CONFIG":
        warnings.warn(
            'THESIS_CONFIG is deprecated, use PRESETS["thesis"] or the preset name "thesis" instead.',
            DeprecationWarning,
            stacklevel=2,
        )
        return PRESETS["thesis"]
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
