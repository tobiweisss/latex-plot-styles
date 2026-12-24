# Changelog

All notable changes to this project are documented here. Versions follow [Semantic Versioning](https://semver.org/);
before 1.0, minor versions may contain breaking changes.

## Unreleased

- new `aspect` argument for `lps.subplots` and `get_size`: height/width of each subplot, e.g. `aspect=1` for square
  or `aspect=0.3` for wide figures (default: golden ratio, as before)
- `get_size` and `lps.subplots` warn when the height is capped at the text height

## 0.3.0

- **Breaking:** figures keep exactly the size of `get_size`. Styles turn on matplotlib's constrained layout, which
  fits the labels into the figure, and `lps.savefig` no longer crops figures that have a layout engine. Before,
  the tight bounding box made the saved width depend on the labels, so figures could be wider than the column.
  `fig.subplots_adjust` is ignored under constrained layout: create the figure with `layout="none"` to keep using
  it. Figures without a layout engine are still cropped.
- **Breaking:** `set_style` and `lps.style` now start from your matplotlibrc defaults, so matplotlib settings changed
  before are discarded instead of kept. Switching between configs no longer leaves settings behind, even with
  different style sheets. Make your own tweaks after `set_style` or inside the `with` block.
- new `lps.rc_params(config)`: the complete matplotlib settings of a config as a dict, e.g. for `mpl.rc_context`
- the config used by `lps.subplots` is now shared across threads, like matplotlib's own settings
- the warning when LaTeX is missing now points at your own code instead of the package
- `lps.latex_available()` is no longer cached, so installing LaTeX during a session is picked up right away
  (`latex_available.cache_clear()` no longer exists)
- `get_size` takes `nrows`/`ncols` like `lps.subplots`; `subplots=(rows, cols)` is deprecated and will be removed
  in 1.0

## 0.2.0

- `use_tex="auto"` is the new default: uses LaTeX if installed, otherwise warns and falls back to matplotlib's math rendering (`use_tex=True` now raises an error if LaTeX is missing)
- new `lps.latex_available()`
- `get_size` caps the figure height at the text height of the config
- support for Python 3.10 to 3.15, matplotlib >= 3.6, seaborn >= 0.12, pydantic >= 2.0
- automated tests and CI
- presets for common document classes (`ieee`, `acm`, `lncs`, Elsevier layouts, `beamer`, ...): `lps.set_style("ieee")`, `lps.get_size("ieee")`, `lps.PRESETS`
- `get_size(span="text")` for figures spanning both columns in two-column documents
- `Config`: new `column_width` and `latex_preamble` fields, all fields except `width` and `height` have defaults
- fallback without LaTeX: fix crash for sans-serif fonts, Computer Modern fonts render with matching math
- `THESIS_CONFIG` is deprecated, use `PRESETS["thesis"]` or `"thesis"` instead
- colorblind-safe palettes (`okabe-ito`, `tol-bright`, `tol-vibrant`, `tol-muted`, `tol-high-contrast`) and `line_styles=True` for grayscale-friendly plots
- `lps.style()` context manager, `lps.subplots()` sized from the active style, `lps.savefig()` with reproducible output

## 0.1.2

- change default colors to seaborn dark

## 0.1.1

- fix typo in package name

## 0.1.0

- basic functionality for matplotlib styles
