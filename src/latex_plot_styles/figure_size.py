"""Compute LaTeX-compatible figure sizes."""

import warnings
from typing import Literal

from .configs import DEFAULT_PRESET, Config, resolve_config
from .utils import _warn_outside_package

# Height/width of the golden ratio, the default aspect of a subplot: https://disq.us/p/2940ij3
GOLDEN_RATIO = (5**0.5 - 1) / 2


def get_size(
    config: Config | str | None = DEFAULT_PRESET,
    width: float | None = None,
    fraction: float = 1,
    subplots: tuple[int, int] | None = None,
    span: Literal["column", "text"] = "column",
    *,
    nrows: int = 1,
    ncols: int = 1,
    aspect: float = GOLDEN_RATIO,
) -> tuple[float, float]:
    """Get a LaTeX-compatible figure size for a given fraction of the text width and a given aspect ratio.

    Parameters
    ----------
    config : Config or str, optional
        Configuration object or preset name (see ``PRESETS``). Default is ``"thesis"``.
    width : float, optional
        Width of the figure in pt, for when you only know a width. If given, ``config``, ``span`` and the height
        limit are ignored. Default is None: the width is taken from the config.
    fraction : float, optional
        Fraction of the text width to occupy. Default is 1.
    subplots : tuple, optional
        Deprecated, use ``nrows`` and ``ncols`` instead.
    span : {"column", "text"}, optional
        In two-column documents, ``"column"`` (default) fits a figure into one column and ``"text"`` spans
        both columns (``figure*``). In one-column documents both give the full text width.
    nrows, ncols : int, optional
        Number of rows and columns of subplots, like in :func:`subplots`. Default is 1.
    aspect : float, optional
        Height/width of one subplot, e.g. ``1`` for square or ``0.3`` for wide plots. Default is the golden ratio
        (0.618). This shapes the figure, not the axes: labels take up part of it. For exactly square axes, e.g.
        a heatmap, also call ``ax.set_box_aspect(1)``.

    Returns
    -------
    tuple
        Figure size in inches. If a config is used, the height is capped at ``config.height``.

    Raises
    ------
    ValueError
        If ``aspect`` is not positive.

    Warns
    -----
    UserWarning
        If the height is capped at ``config.height``, so the subplots are flatter than ``aspect``.
    """
    # Inspired by https://jwalton.info/Embed-Publication-Matplotlib-Latex/
    if subplots is not None:
        if (nrows, ncols) != (1, 1):
            raise TypeError("Pass either subplots or nrows/ncols, not both.")
        warnings.warn(
            "get_size(subplots=(rows, cols)) is deprecated, use get_size(nrows=rows, ncols=cols) instead.",
            DeprecationWarning,
            stacklevel=2,
        )
        nrows, ncols = subplots
    if aspect <= 0:
        raise ValueError(f"aspect must be positive, got {aspect}.")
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

    # Figure width in inches
    fig_width_in = fig_width_pt * inches_per_pt
    # Figure height in inches
    fig_height_in = fig_width_in * aspect * (nrows / ncols)
    if max_height is not None and fig_height_in > max_height * inches_per_pt:
        _warn_outside_package(
            f"The figure is {fig_height_in / inches_per_pt:.0f}pt high, more than the text height of "
            f"{max_height:.0f}pt: its height is reduced, so the subplots are flatter than aspect={aspect:.3g}. "
            "Use fewer rows or a smaller aspect."
        )
        fig_height_in = max_height * inches_per_pt

    return (fig_width_in, fig_height_in)
