"""The LaTeX module: detect a LaTeX installation usable by matplotlib and decide whether to use it."""

import shutil
import sys
import warnings
from typing import Literal

# Executables matplotlib needs for ``text.usetex``: latex for typesetting, dvipng for raster
# output (PNG) and Ghostscript for PostScript output.
REQUIRED_EXECUTABLES = ("latex", "dvipng", "gs")


def _find_executable(name: str) -> str | None:
    """Return the path of an executable on the ``PATH``, or ``None``. Replaced by tests to simulate LaTeX."""
    return shutil.which(name)


def missing_latex_executables() -> list[str]:
    """Return the executables required for ``text.usetex`` that are not on the ``PATH``."""
    return [exe for exe in REQUIRED_EXECUTABLES if _find_executable(exe) is None]


def latex_available() -> bool:
    """Return whether all executables required for ``text.usetex`` are installed.

    Checked on every call, so installing LaTeX during a session is picked up immediately.
    """
    return not missing_latex_executables()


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


def resolve_use_tex(use_tex: bool | Literal["auto"]) -> bool:
    """Decide whether to render text with LaTeX for a ``Config.use_tex`` value.

    ``False`` never uses LaTeX, ``True`` requires it, and ``"auto"`` uses it if it is installed and falls back to
    matplotlib's mathtext otherwise (the LaTeX fallback).

    Raises
    ------
    RuntimeError
        If ``use_tex`` is ``True`` but LaTeX is not installed.

    Warns
    -----
    UserWarning
        If ``use_tex`` is ``"auto"`` and LaTeX is not installed.
    """
    if use_tex is False:
        return False
    if latex_available():
        return True
    missing = ", ".join(missing_latex_executables())
    if use_tex is True:
        raise RuntimeError(
            f"use_tex=True requires a LaTeX installation, but these executables were not found: {missing}. "
            "Install LaTeX (e.g. "
            '"sudo apt install texlive-latex-extra texlive-fonts-recommended cm-super dvipng ghostscript") '
            "or set use_tex=False to use matplotlib's mathtext instead."
        )
    _warn_outside_package(
        f"LaTeX not found (missing: {missing}). Falling back to matplotlib's mathtext. "
        "Plots will look similar, but fonts may differ slightly from your LaTeX document."
    )
    return False
