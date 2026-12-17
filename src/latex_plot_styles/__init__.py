"""Matplotlib styles and figure sizes for publication-ready plots in LaTeX documents."""

from .configs import THESIS_CONFIG, Config
from .figure_size import get_size
from .latex import latex_available
from .matplotlib_style import set_style

__all__ = [
    "THESIS_CONFIG",
    "Config",
    "get_size",
    "latex_available",
    "set_style",
]
