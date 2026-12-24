"""Style configuration objects and predefined presets for common LaTeX document classes."""

from typing import Literal

from pydantic import BaseModel


class Config(BaseModel):
    r"""Plot style configuration: fonts, font sizes, stylesheet, color palette and LaTeX text dimensions (pt).

    Measure the dimensions of your own document by adding ``\typeout{\the\textwidth}`` (likewise ``\columnwidth``
    and ``\textheight``) to its body, after ``\maketitle`` as some classes switch to two columns there.

    ``use_tex`` controls text rendering: ``True`` requires LaTeX, ``False`` uses matplotlib's mathtext,
    and ``"auto"`` uses LaTeX if it is installed and falls back to mathtext otherwise.
    ``latex_preamble`` is added to the preamble LaTeX uses for the plot's text, e.g. to load font packages
    or ``siunitx``. It is ignored when rendering without LaTeX.

    ``color_palette`` is a name from ``PALETTES`` (colorblind-safe), any seaborn palette name, or a list of colors.
    ``line_styles=True`` also cycles line styles, so lines stay distinguishable when printed in grayscale.
    """

    width: float
    height: float
    column_width: float | None = None
    use_tex: bool | Literal["auto"] = "auto"
    font_family: str = "serif"
    font: str = "Computer Modern Roman"
    latex_preamble: str = ""
    axes_labelsize: int = 8
    font_size: int = 8
    legend_fontsize: int = 8
    xtick_labelsize: int = 8
    ytick_labelsize: int = 8
    stylesheet_name: str = "seaborn-v0_8"
    color_palette: str | list[str] = "deep"
    line_styles: bool = False


# Preset used when no Config is given.
DEFAULT_PRESET = "thesis"

# Dimensions measured with TeX Live 2025 (\the\textwidth, \the\columnwidth, \the\textheight in the body).
PRESETS: dict[str, Config] = {
    # Thesis layout this package was originally written for
    "thesis": Config(font="Palatino", width=455.24411, height=654.41351),
    # \documentclass[a4paper,10pt]{article}
    "article": Config(width=345.0, height=598.0),
    # \documentclass[conference]{IEEEtran} (journal: same widths, textheight 696pt)
    "ieee": Config(font="Times", width=516.0, column_width=252.0, height=672.0),
    # \documentclass[sigconf]{acmart}; needs the libertine and newtx LaTeX packages
    "acm": Config(
        font="Linux Libertine",
        latex_preamble=r"\usepackage[tt=false,type1=true]{libertine}\usepackage[libertine]{newtxmath}",
        width=506.295,
        column_width=241.14749,
        height=626.0,
    ),
    # \documentclass{llncs}
    "lncs": Config(width=347.12354, height=549.13828),
    # \documentclass[preprint]{elsarticle} (also review, which only changes the line spacing)
    "elsevier-preprint": Config(width=345.0, height=550.0),
    # \documentclass[1p]{elsarticle}
    "elsevier-1p": Config(width=384.0, height=562.0),
    # \documentclass[3p]{elsarticle}
    "elsevier-3p": Config(width=468.0, height=622.0),
    # \documentclass[3p,twocolumn]{elsarticle}
    "elsevier-3p-twocolumn": Config(width=468.0, column_width=222.0, height=622.0),
    # \documentclass[5p]{elsarticle} (always two columns)
    "elsevier-5p": Config(width=522.0, column_width=252.0, height=682.0),
    # \documentclass[aspectratio=169]{beamer}
    "beamer": Config(
        font_family="sans-serif",
        font="Computer Modern Sans Serif",
        # Sans-serif math like beamer's default font theme (matplotlib renders tick labels as math, too).
        latex_preamble=r"\usepackage{sansmath}\sansmath",
        axes_labelsize=10,
        font_size=10,
        legend_fontsize=10,
        xtick_labelsize=10,
        ytick_labelsize=10,
        width=398.3386,
        height=252.0748,
    ),
}


def resolve_config(config: Config | str) -> Config:
    """Return ``config`` itself or the preset with that name.

    Raises
    ------
    ValueError
        If ``config`` is a string that is not a preset name.
    """
    if isinstance(config, Config):
        return config
    try:
        return PRESETS[config]
    except KeyError:
        raise ValueError(f"Unknown preset {config!r}. Available presets: {', '.join(PRESETS)}.") from None
