"""Detect whether a LaTeX installation usable by matplotlib is available."""

import shutil
import subprocess
from functools import cache
from pathlib import PurePath

# Executables matplotlib needs for ``text.usetex``: latex for typesetting, dvipng for raster output (PNG),
# Ghostscript for PostScript output and kpsewhich to locate TeX files and fonts.
REQUIRED_EXECUTABLES = ("latex", "dvipng", "gs", "kpsewhich")

# LaTeX packages loaded by matplotlib's usetex preamble (see matplotlib.texmanager). type1ec is part of
# cm-super, which matplotlib requires for its default monospace and sans-serif fonts.
REQUIRED_PACKAGES = (
    "fix-cm.sty",
    "type1cm.sty",
    "type1ec.sty",
    "inputenc.sty",
    "geometry.sty",
    "underscore.sty",
    "textcomp.sty",
)

# Files needed for fonts matplotlib supports in usetex mode (lowercase font name -> files): the package
# matplotlib loads and the font metrics, which may be missing even if the package is installed
# (e.g. Palatino's are in texlive-fonts-recommended, mathpazo.sty is in the LaTeX base install).
FONT_FILES = {
    "palatino": ("mathpazo.sty", "pplr7t.tfm", "zplmr7m.tfm"),
    "times": ("mathptmx.sty", "ptmr7t.tfm"),
    "helvetica": ("helvet.sty", "phvr7t.tfm"),
    "charter": ("charter.sty", "bchr7t.tfm"),
    "courier": ("courier.sty", "pcrr7t.tfm"),
    "avant garde": ("avant.sty", "pagk7t.tfm"),
    "zapf chancery": ("chancery.sty", "pzcmi7t.tfm"),
}


def _find_tex_files(names: list[str]) -> set[str]:
    """Return the subset of ``names`` that kpsewhich can locate."""
    try:
        result = subprocess.run(["kpsewhich", *names], capture_output=True, text=True, timeout=30, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return set()
    return {PurePath(line).name for line in result.stdout.splitlines() if line}


@cache
def missing_latex_requirements(font: str | None = None) -> tuple[str, ...]:
    """Return the executables and LaTeX files required for ``text.usetex`` that are missing.

    Parameters
    ----------
    font : str, optional
        Font that will be used. If matplotlib needs extra LaTeX files for it (e.g. ``mathpazo`` and the
        Palatino font metrics), those are checked as well.

    Returns
    -------
    tuple of str
        Missing executable and file names (``.sty``, ``.tfm``); empty if everything is installed. The result is
        cached, call ``missing_latex_requirements.cache_clear()`` after installing LaTeX in a running session.
    """
    missing = [exe for exe in REQUIRED_EXECUTABLES if shutil.which(exe) is None]
    if "kpsewhich" in missing:
        return tuple(missing)  # packages cannot be checked without kpsewhich
    files = list(REQUIRED_PACKAGES)
    if font is not None:
        files.extend(FONT_FILES.get(font.lower(), ()))
    found = _find_tex_files(files)
    return tuple(missing + [file for file in files if file not in found])


def latex_available(font: str | None = None) -> bool:
    """Return whether everything matplotlib needs for ``text.usetex`` (with the given font) is installed.

    Parameters
    ----------
    font : str, optional
        Font that will be used, e.g. ``"Palatino"``. Checks the extra LaTeX files matplotlib needs for it.
    """
    return not missing_latex_requirements(font)
