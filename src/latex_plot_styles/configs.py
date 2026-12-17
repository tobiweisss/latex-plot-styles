"""Style configuration objects and predefined configs."""

from typing import Literal

from pydantic import BaseModel


class Config(BaseModel):
    """Plot style configuration: fonts, font sizes, stylesheet, color palette and LaTeX text dimensions (pt).

    ``use_tex`` controls text rendering: ``True`` requires LaTeX, ``False`` uses matplotlib's mathtext,
    and ``"auto"`` uses LaTeX if it is installed and falls back to mathtext otherwise.
    """

    use_tex: bool | Literal["auto"]
    font_family: str
    font: str
    axes_labelsize: int
    font_size: int
    legend_fontsize: int
    xtick_labelsize: int
    ytick_labelsize: int
    stylesheet_name: str
    width: float
    height: float
    color_palette: str


THESIS_CONFIG = Config(
    use_tex="auto",
    font_family="serif",
    font="Palatino",
    axes_labelsize=8,
    font_size=8,
    legend_fontsize=8,
    xtick_labelsize=8,
    ytick_labelsize=8,
    stylesheet_name="seaborn-v0_8",
    width=455.24411,
    height=654.41351,
    color_palette="deep",
)
