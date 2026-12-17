"""Apply a configuration to matplotlib and seaborn."""

import warnings

import matplotlib as mpl
import matplotlib.pyplot as plt
import seaborn as sns

from .configs import THESIS_CONFIG, Config
from .latex import missing_latex_requirements

# Metric-compatible clones of common LaTeX fonts, tried in order when rendering without LaTeX.
FONT_ALTERNATIVES: dict[str, list[str]] = {
    "Palatino": ["TeX Gyre Pagella", "Palatino Linotype", "URW Palladio L", "P052"],
    "Times": ["TeX Gyre Termes", "Times New Roman", "Nimbus Roman", "Nimbus Roman No9 L"],
    "Helvetica": ["TeX Gyre Heros", "Arial", "Nimbus Sans", "Nimbus Sans L"],
}


def _resolve_use_tex(use_tex: bool | str, font: str) -> bool:
    """Decide whether to render text with LaTeX.

    Warns when ``"auto"`` falls back to mathtext and raises when ``True`` is requested without LaTeX.
    """
    if use_tex is False:
        return False
    missing_requirements = missing_latex_requirements(font)
    if not missing_requirements:
        return True
    missing = ", ".join(missing_requirements)
    if use_tex is True:
        raise RuntimeError(
            f"use_tex=True requires a LaTeX installation, but these executables or packages were not found: {missing}. "
            'Install LaTeX (e.g. "sudo apt install texlive-latex-extra cm-super dvipng ghostscript") '
            'or set use_tex="auto" to fall back to matplotlib\'s mathtext.'
        )
    warnings.warn(
        f"LaTeX not found or incomplete (missing: {missing}). Falling back to matplotlib's mathtext. "
        "Plots will look similar, but fonts may differ slightly from your LaTeX document.",
        stacklevel=3,
    )
    return False


def _font_rcparams(config: Config, use_tex: bool) -> dict[str, object]:
    """Return the font-related rcParams for LaTeX or mathtext rendering."""
    family = config.font_family
    if use_tex:
        return {f"font.{family}": [config.font]}
    fallbacks = [*FONT_ALTERNATIVES.get(config.font, []), *mpl.rcParamsDefault.get(f"font.{family}", [])]
    return {
        f"font.{family}": [config.font, *fallbacks],
        # Render math in the same font as the text instead of matplotlib's default DejaVu Sans.
        "mathtext.fontset": "custom",
        "mathtext.rm": family,
        "mathtext.it": f"{family}:italic",
        "mathtext.bf": f"{family}:bold",
        # Computer Modern's calligraphic capitals (bundled with matplotlib), as used by LaTeX's \mathcal.
        # The default "cursive" is missing on many systems and makes matplotlib log font warnings.
        "mathtext.cal": "cmsy10",
    }


def set_style(
    config: Config = THESIS_CONFIG,
) -> None:
    """Set the style of the plot according to the configuration object.

    Parameters
    ----------
    config : Config, optional
        Configuration object. Default is THESIS_CONFIG.

    Raises
    ------
    RuntimeError
        If ``config.use_tex`` is ``True`` but LaTeX is not installed.

    Warns
    -----
    UserWarning
        If ``config.use_tex`` is ``"auto"`` and LaTeX is not installed.
    """
    use_tex = _resolve_use_tex(config.use_tex, config.font)
    tex_fonts = {
        "text.usetex": use_tex,
        "font.family": config.font_family,
        **_font_rcparams(config, use_tex),
        "axes.labelsize": config.axes_labelsize,
        "font.size": config.font_size,
        "legend.fontsize": config.legend_fontsize,
        "xtick.labelsize": config.xtick_labelsize,
        "ytick.labelsize": config.ytick_labelsize,
    }
    plt.style.use(config.stylesheet_name)
    plt.style.use(tex_fonts)
    colors = sns.color_palette(config.color_palette)
    sns.set_palette(colors)
