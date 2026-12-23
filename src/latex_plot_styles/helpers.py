"""Convenience wrappers around matplotlib: temporary styles, document-sized figures, reproducible saving."""

from collections.abc import Generator
from contextlib import contextmanager
from os import PathLike
from pathlib import Path
from typing import Any, Literal

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from .configs import Config, resolve_config
from .figure_size import get_size
from .matplotlib_style import _active_config, set_style

# Metadata entries that contain the current date, per output format.
_DATE_METADATA = {"pdf": "CreationDate", "svg": "Date"}


@contextmanager
def style(config: Config | str = "thesis") -> Generator[Config, None, None]:
    """Apply a style only inside a ``with`` block.

    All rcParams changed by :func:`set_style` are restored when the block ends, also after an error.
    Inside the block, :func:`subplots` uses this config by default.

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
    token = _active_config.set(None)
    try:
        with mpl.rc_context():
            config = resolve_config(config)
            set_style(config)
            yield config
    finally:
        _active_config.reset(token)


def subplots(
    nrows: int = 1,
    ncols: int = 1,
    *,
    config: Config | str | None = None,
    fraction: float = 1,
    span: Literal["column", "text"] = "column",
    **kwargs: Any,  # noqa: ANN401
) -> tuple[Figure, Any]:
    """Create a figure and subplots sized for the document, like ``plt.subplots``.

    Parameters
    ----------
    nrows, ncols : int, optional
        Number of rows and columns of subplots. Default is 1.
    config : Config or str, optional
        Configuration object or preset name. Default is the config of the enclosing :func:`style` block or
        the last :func:`set_style` call, and ``"thesis"`` if there is none.
    fraction : float, optional
        Fraction of the width to occupy. Default is 1.
    span : {"column", "text"}, optional
        See :func:`get_size`. Default is ``"column"``.
    **kwargs
        Passed on to ``plt.subplots``, e.g. ``sharex``.

    Returns
    -------
    tuple
        The figure and the axes, as returned by ``plt.subplots``.
    """
    if config is None:
        config = _active_config.get() or "thesis"
    figsize = get_size(config, fraction=fraction, subplots=(nrows, ncols), span=span)
    return plt.subplots(nrows, ncols, figsize=figsize, **kwargs)


def savefig(path: str | PathLike[str], fig: Figure | None = None, **kwargs: Any) -> None:  # noqa: ANN401
    """Save a figure with a tight bounding box and without creation date, so the output is reproducible.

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
    kwargs.setdefault("bbox_inches", "tight")
    if fmt in _DATE_METADATA:
        kwargs["metadata"] = {_DATE_METADATA[fmt]: None, **(kwargs.get("metadata") or {})}
    # SVG element ids are random unless a salt is set.
    salt = mpl.rcParams["svg.hashsalt"] or "latex-plot-styles"
    with mpl.rc_context({"svg.hashsalt": salt}):
        fig.savefig(path, **kwargs)
