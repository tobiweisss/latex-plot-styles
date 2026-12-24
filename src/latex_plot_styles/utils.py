"""Helpers shared by the package's modules."""

import sys
import warnings


def _warn_outside_package(message: str) -> None:
    """Warn with the location of the first caller outside this package, e.g. the user's ``set_style`` call."""
    frame = sys._getframe(1)
    level = 2
    while frame.f_back is not None and frame.f_globals.get("__name__", "").startswith(
        ("latex_plot_styles", "contextlib")
    ):
        frame = frame.f_back
        level += 1
    warnings.warn(message, stacklevel=level)
