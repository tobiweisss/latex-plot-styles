"""Apply a configuration to matplotlib and seaborn."""

import warnings
from contextvars import ContextVar
from typing import TYPE_CHECKING

import matplotlib as mpl
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.rcsetup import cycler

from .configs import Config, resolve_config
from .latex import latex_available, missing_latex_executables
from .palettes import LINE_STYLES, PALETTES

if TYPE_CHECKING:
    from cycler import Cycler  # installed with matplotlib

# Config applied by the last set_style call; used by the helpers when no config is given.
_active_config: ContextVar[Config | None] = ContextVar("active_config", default=None)

# Metric-compatible clones of common LaTeX fonts, tried in order when rendering without LaTeX.
FONT_ALTERNATIVES: dict[str, list[str]] = {
    "Palatino": ["TeX Gyre Pagella", "Palatino Linotype", "URW Palladio L", "P052"],
    "Times": ["TeX Gyre Termes", "Times New Roman", "Nimbus Roman", "Nimbus Roman No9 L"],
    "Helvetica": ["TeX Gyre Heros", "Arial", "Nimbus Sans", "Nimbus Sans L"],
    "Linux Libertine": ["Linux Libertine O", "Libertinus Serif"],
    # cmr10 is bundled with matplotlib, so Computer Modern Roman always resolves. Its sans-serif sibling cmss10
    # is not used: it has no bold, italic or minus sign, so DejaVu Sans is the better fallback there.
    "Computer Modern Roman": ["CMU Serif", "Latin Modern Roman", "cmr10"],
    "Computer Modern Sans Serif": ["CMU Sans Serif", "Latin Modern Sans"],
}


def _resolve_use_tex(use_tex: bool | str) -> bool:
    """Decide whether to render text with LaTeX.

    Warns when ``"auto"`` falls back to mathtext and raises when ``True`` is requested without LaTeX.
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
    warnings.warn(
        f"LaTeX not found (missing: {missing}). Falling back to matplotlib's mathtext. "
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
    if config.font == "Computer Modern Roman":
        return {
            f"font.{family}": [config.font, *fallbacks],
            # Matplotlib's built-in Computer Modern math, matching LaTeX's default.
            "mathtext.fontset": "cm",
            # cmr10 has no unicode minus sign, so render tick labels with mathtext as well.
            "axes.formatter.use_mathtext": True,
        }
    # mathtext uses fontconfig patterns, where the generic sans-serif family is called "sans".
    math_family = "sans" if family == "sans-serif" else family
    return {
        f"font.{family}": [config.font, *fallbacks],
        # Render math in the same font as the text instead of matplotlib's default DejaVu Sans.
        "mathtext.fontset": "custom",
        "mathtext.rm": math_family,
        "mathtext.it": f"{math_family}:italic",
        "mathtext.bf": f"{math_family}:bold",
        # Computer Modern's calligraphic capitals (bundled with matplotlib), as used by LaTeX's \mathcal.
        # The default "cursive" is missing on many systems and makes matplotlib log font warnings.
        "mathtext.cal": "cmsy10",
        # Reset in case a Computer Modern config was applied before.
        "axes.formatter.use_mathtext": False,
    }


def set_style(
    config: Config | str = "thesis",
) -> None:
    """Set the style of the plot according to the configuration object.

    Parameters
    ----------
    config : Config or str, optional
        Configuration object or preset name (see ``PRESETS``). Default is ``"thesis"``.

    Raises
    ------
    RuntimeError
        If ``config.use_tex`` is ``True`` but LaTeX is not installed.
    ValueError
        If ``config`` is not a known preset name.

    Warns
    -----
    UserWarning
        If ``config.use_tex`` is ``"auto"`` and LaTeX is not installed.
    """
    config = resolve_config(config)
    _active_config.set(config)
    use_tex = _resolve_use_tex(config.use_tex)
    tex_fonts = {
        "text.usetex": use_tex,
        "text.latex.preamble": config.latex_preamble if use_tex else "",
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
    plt.rcParams["axes.prop_cycle"] = _prop_cycle(config)


def _prop_cycle(config: Config) -> "Cycler":
    palette = config.color_palette
    if isinstance(palette, str) and palette in PALETTES:
        colors = list(PALETTES[palette])
    else:
        colors = sns.color_palette(palette).as_hex()
    cycle = cycler(color=colors)
    if config.line_styles:
        cycle += cycler(linestyle=[LINE_STYLES[i % len(LINE_STYLES)] for i in range(len(colors))])
    return cycle
