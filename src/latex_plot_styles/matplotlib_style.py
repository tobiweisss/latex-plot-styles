"""The style module: turn a Config into matplotlib settings and apply them."""

import sys
import warnings
from collections.abc import Generator
from contextlib import contextmanager
from typing import TYPE_CHECKING, Any

import matplotlib as mpl
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.rcsetup import cycler

from .configs import DEFAULT_PRESET, Config, resolve_config
from .latex import latex_available, missing_latex_executables
from .palettes import LINE_STYLES, PALETTES

if TYPE_CHECKING:
    from cycler import Cycler  # installed with matplotlib

# Settings matplotlib never lets style sheets change (backend, interactive mode, ...); Style settings leave them
# alone, too. Copy of matplotlib's STYLE_BLACKLIST, which is not public; tests check that both stay in sync.
NOT_STYLE_SETTINGS = frozenset(
    {
        "backend",
        "backend_fallback",
        "date.epoch",
        "docstring.hardcopy",
        "figure.max_open_warning",
        "figure.raise_window",
        "interactive",
        "savefig.directory",
        "timezone",
        "tk.window_focus",
        "toolbar",
        "webagg.address",
        "webagg.open_in_browser",
        "webagg.port",
        "webagg.port_retries",
    }
)

# The Active Config: the Config applied last, one per process like matplotlib's rcParams.
_active_config: Config | None = None


def active_config() -> Config:
    """Return the Active Config, or the default preset if no Config was applied yet."""
    return _active_config if _active_config is not None else resolve_config(DEFAULT_PRESET)


def _set_active_config(config: Config | None) -> Config | None:
    """Replace the Active Config and return the previous one (``None`` resets to the default preset)."""
    global _active_config
    previous, _active_config = _active_config, config
    return previous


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
    _warn_outside_package(
        f"LaTeX not found (missing: {missing}). Falling back to matplotlib's mathtext. "
        "Plots will look similar, but fonts may differ slightly from your LaTeX document."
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
    }


def _base_settings(stylesheet: str) -> dict[str, Any]:
    """Return the user's matplotlibrc defaults overlaid with a style sheet, without changing the global rcParams."""
    with mpl.rc_context():
        mpl.rc_file_defaults()
        plt.style.use(stylesheet)
        return {key: mpl.rcParams[key] for key in mpl.rcParams if key not in NOT_STYLE_SETTINGS}


def rc_params(config: Config | str = DEFAULT_PRESET, *, use_tex: bool | None = None) -> dict[str, Any]:
    """Return the Style settings of a Config: the complete matplotlib rcParams it produces.

    The result starts from the user's matplotlibrc defaults, so it is fully determined by the config and does not
    depend on settings changed earlier. Pass it to ``mpl.rc_context`` or ``plt.rcParams.update``, or save it as a
    ``.mplstyle`` file. :func:`set_style` and :func:`style` apply it.

    Parameters
    ----------
    config : Config or str, optional
        Configuration object or preset name (see ``PRESETS``). Default is ``"thesis"``.
    use_tex : bool, optional
        Render text with LaTeX or not, overriding ``config.use_tex`` without checking for LaTeX.
        Default is ``None``: decide from ``config.use_tex``.

    Raises
    ------
    RuntimeError
        If LaTeX is required (``use_tex=True``) but not installed.
    ValueError
        If ``config`` is not a known preset name.

    Warns
    -----
    UserWarning
        If ``config.use_tex`` is ``"auto"`` and LaTeX is not installed.
    """
    config = resolve_config(config)
    tex = _resolve_use_tex(config.use_tex) if use_tex is None else use_tex
    settings = {
        **_base_settings(config.stylesheet_name),
        "text.usetex": tex,
        "text.latex.preamble": config.latex_preamble if tex else "",
        "font.family": config.font_family,
        **_font_rcparams(config, tex),
        "axes.labelsize": config.axes_labelsize,
        "font.size": config.font_size,
        "legend.fontsize": config.legend_fontsize,
        "xtick.labelsize": config.xtick_labelsize,
        "ytick.labelsize": config.ytick_labelsize,
        "axes.prop_cycle": _prop_cycle(config),
    }
    # Validate like matplotlib does, so values have the form rcParams stores (e.g. "serif" -> ["serif"]).
    return dict(mpl.RcParams(settings).items())


def set_style(config: Config | str = DEFAULT_PRESET) -> None:
    """Apply a Config for the rest of the session and make it the Active Config.

    Every setting is replaced by the config's Style settings (see :func:`rc_params`): matplotlib settings changed
    before are discarded, so apply personal tweaks after this call.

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
    # matplotlib's type hints only accept literal rcParams keys; the keys come from rcParams themselves.
    settings: dict[Any, Any] = rc_params(config)
    mpl.rcParams.update(settings)
    _set_active_config(config)


@contextmanager
def style(config: Config | str = DEFAULT_PRESET) -> Generator[Config, None, None]:
    """Apply a Config only inside a ``with`` block.

    Like :func:`set_style`, but all matplotlib settings and the Active Config are restored when the block ends,
    also after an error.

    Parameters
    ----------
    config : Config or str, optional
        Configuration object or preset name (see ``PRESETS``). Default is ``"thesis"``.

    Yields
    ------
    Config
        The applied configuration.

    Examples
    --------
    >>> with lps.style("ieee"):
    ...     fig, ax = lps.subplots()
    """
    config = resolve_config(config)
    settings: dict[Any, Any] = rc_params(config)
    previous = _set_active_config(config)
    try:
        with mpl.rc_context(settings):
            yield config
    finally:
        _set_active_config(previous)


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
