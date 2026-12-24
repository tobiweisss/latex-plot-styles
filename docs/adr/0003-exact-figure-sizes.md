# Saved figures have exactly the size of get_size

Styles turn on matplotlib's constrained layout (`figure.constrained_layout.use`) with a 1pt margin, and `lps.savefig` only crops figures that have no layout engine. Before, `savefig` always used `bbox_inches="tight"`, which crops to the content and adds `pad_inches`. The saved width then depended on the labels: a one-column IEEE figure came out 252pt wide in one plot and 259.5pt in another, wider than the column it was sized for. Subfigures with different y-labels got different widths. The package promises figures that need no `width=` in `\includegraphics`, and only an exact size keeps that promise. We chose constrained layout over `tight_layout` because it is a layout engine that stays active, so figures created with plain `plt.subplots` inside a style get it too, and `savefig` can tell from the engine whether the figure fits its size.

The margin is 1pt rather than 0: with 0, text at the edge of a subplot grid stuck out of the figure by a fraction of a pixel and was clipped.

## Consequences

- `fig.subplots_adjust` has no effect under constrained layout. Users who position subplots themselves create the figure with `layout="none"` and get the old cropping behavior.
- Calling `fig.tight_layout()` inside a style makes matplotlib warn, because it conflicts with constrained layout. seaborn's figure-level functions (`relplot`, `catplot`, ...) call it internally. In current matplotlib versions (checked: 3.11; not in 3.6) the call replaces constrained layout, and `savefig` then crops the figure like one without a layout engine.
- An explicit `bbox_inches` passed to `savefig` still wins, and a `savefig.bbox: tight` in the user's matplotlibrc does not apply to figures with a layout engine.
