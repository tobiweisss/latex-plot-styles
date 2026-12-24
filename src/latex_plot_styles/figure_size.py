"""Compute LaTeX-compatible figure sizes."""

from typing import Literal

from .configs import DEFAULT_PRESET, Config, resolve_config


def get_size(
    config: Config | str | None = DEFAULT_PRESET,
    width: float | None = None,
    fraction: float = 1,
    subplots: tuple[int, int] = (1, 1),
    span: Literal["column", "text"] = "column",
) -> tuple[float, float]:
    """Get a LaTeX-compatible figure size for a given fraction of the text width and a given aspect ratio.

    Parameters
    ----------
    config : Config or str, optional
        Configuration object or preset name (see ``PRESETS``). Default is ``"thesis"``.
    width : float|None
        Width of the plot in points. Default is None and the width is taken from the config object.
        If the width is provided, the config object is ignored.
    fraction : float, optional
        Fraction of the text width to occupy. Default is 1.
    subplots : tuple, optional
        Number of subplots. Default is (1,1).
    span : {"column", "text"}, optional
        In two-column documents, ``"column"`` (default) fits a figure into one column and ``"text"`` spans
        both columns (``figure*``). In one-column documents both give the full text width.

    Returns
    -------
    tuple
        Figure size in inches. If a config is used, the height is capped at ``config.height``.
    """
    # Inspired by https://jwalton.info/Embed-Publication-Matplotlib-Latex/
    if width is None:
        if config is None:
            raise ValueError("At least one of width or config must be provided.")
        config = resolve_config(config)
        width = config.column_width if span == "column" and config.column_width is not None else config.width
        max_height = config.height
    else:
        max_height = None

    fig_width_pt = width * fraction
    # Convert from pt to inches
    inches_per_pt = 1 / 72.27

    # Golden ratio to set aesthetic figure height
    # https://disq.us/p/2940ij3
    golden_ratio = (5**0.5 - 1) / 2

    # Figure width in inches
    fig_width_in = fig_width_pt * inches_per_pt
    # Figure height in inches
    fig_height_in = fig_width_in * golden_ratio * (subplots[0] / subplots[1])
    if max_height is not None:
        fig_height_in = min(fig_height_in, max_height * inches_per_pt)

    return (fig_width_in, fig_height_in)
