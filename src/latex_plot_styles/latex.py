"""Detect whether a LaTeX installation usable by matplotlib is available."""

import shutil
from functools import cache

# Executables matplotlib needs for ``text.usetex``: latex for typesetting, dvipng for raster
# output (PNG) and Ghostscript for PostScript output.
REQUIRED_EXECUTABLES = ("latex", "dvipng", "gs")


def missing_latex_executables() -> list[str]:
    """Return the executables required for ``text.usetex`` that are not on the ``PATH``."""
    return [exe for exe in REQUIRED_EXECUTABLES if shutil.which(exe) is None]


@cache
def latex_available() -> bool:
    """Return whether all executables required for ``text.usetex`` are installed.

    The result is cached. Call ``latex_available.cache_clear()`` after installing LaTeX
    in a running session.
    """
    return not missing_latex_executables()
