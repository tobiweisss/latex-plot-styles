"""Convenience wrappers around matplotlib: document-sized figures and reproducible saving."""

from os import PathLike
from pathlib import Path
from typing import Any, Literal

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.layout_engine import PlaceHolderLayoutEngine

from .configs import Config
from .figure_size import GOLDEN_RATIO, get_size
from .matplotlib_style import active_config

# Metadata entries that contain the current date, per output format.
_DATE_METADATA = {"pdf": "CreationDate", "svg": "Date"}


def subplots(
    nrows: int = 1,
    ncols: int = 1,
    *,
    config: Config | str | None = None,
    fraction: float = 1,
    span: Literal["column", "text"] = "column",
    aspect: float = GOLDEN_RATIO,
    **kwargs: Any,  # noqa: ANN401
) -> tuple[Figure, Any]:
    """Create a figure and subplots sized for the document, like ``plt.subplots``.

    Parameters
    ----------
    nrows, ncols : int, optional
        Number of rows and columns of subplots. Default is 1.
    config : Config or str, optional
        Configuration object or preset name. Default is the Active Config: the config of the enclosing
        :func:`style` block or the last :func:`set_style` call, and ``"thesis"`` if there is none.
    fraction : float, optional
        Fraction of the width to occupy. Default is 1.
    span : {"column", "text"}, optional
        See :func:`get_size`. Default is ``"column"``.
    aspect : float, optional
        Height/width of one subplot, see :func:`get_size`. Default is the golden ratio (0.618).
    **kwargs
        Passed on to ``plt.subplots``, e.g. ``sharex``.

    Returns
    -------
    tuple
        The figure and the axes, as returned by ``plt.subplots``.
    """
    figsize = get_size(
        config if config is not None else active_config(),
        fraction=fraction,
        nrows=nrows,
        ncols=ncols,
        span=span,
        aspect=aspect,
    )
    return plt.subplots(nrows, ncols, figsize=figsize, **kwargs)


def savefig(path: str | PathLike[str], fig: Figure | None = None, **kwargs: Any) -> None:  # noqa: ANN401
    r"""Save a figure at its exact size and without creation date, so the output is reproducible.

    Figures created inside a :func:`style` use constrained layout, which fits all labels inside the figure size,
    so the saved file has exactly the size of :func:`get_size` and needs no ``width=`` in ``\includegraphics``.
    Figures without a layout engine (created outside a style, with ``layout="none"``, or after
    ``fig.tight_layout()``) are saved with a tight bounding box instead, so their labels are not cut off.

    Without LaTeX, saving the same plot twice gives byte-identical PDF and SVG files, so regenerated plots do not
    show up as changes in version control. PDFs rendered with LaTeX (``use_tex``) still differ between runs, because
    matplotlib names the embedded font subsets randomly.

    Parameters
    ----------
    path : str or path-like
        Output file. The format is taken from the suffix unless ``format`` is given.
    fig : Figure, optional
        Figure to save. Default is the current figure.
    **kwargs
        Passed on to ``Figure.savefig`` and override the defaults, e.g. ``bbox_inches`` or ``metadata``.
    """
    fig = fig if fig is not None else plt.gcf()
    fmt = (kwargs.get("format") or Path(path).suffix.lstrip(".") or mpl.rcParams["savefig.format"]).lower()
    # SVG element ids are random unless a salt is set.
    # matplotlib's type hints only accept literal rcParams keys.
    settings: dict[Any, Any] = {"svg.hashsalt": mpl.rcParams["svg.hashsalt"] or "latex-plot-styles"}
    if "bbox_inches" not in kwargs:
        # Without a layout engine, labels may stick out of the figure: crop to the content instead. "standard"
        # keeps the exact size, even if the user's matplotlibrc sets savefig.bbox to "tight".
        engine = fig.get_layout_engine()
        no_layout = engine is None or isinstance(engine, PlaceHolderLayoutEngine)
        settings["savefig.bbox"] = "tight" if no_layout else "standard"
    if fmt in _DATE_METADATA:
        kwargs["metadata"] = {_DATE_METADATA[fmt]: None, **(kwargs.get("metadata") or {})}
    with mpl.rc_context(settings):
        fig.savefig(path, **kwargs)
