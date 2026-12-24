# latex-plot-styles

[![CI](https://github.com/tobiweisss/latex-plot-styles/actions/workflows/ci.yml/badge.svg)](https://github.com/tobiweisss/latex-plot-styles/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/latex-plot-styles)](https://pypi.org/project/latex-plot-styles/)
[![Python versions](https://img.shields.io/pypi/pyversions/latex-plot-styles)](https://pypi.org/project/latex-plot-styles/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](https://github.com/tobiweisss/latex-plot-styles/blob/main/LICENSE)

**Matplotlib figures that fit your LaTeX document:** the right size, the document's fonts, readable text, and
colorblind-safe colors, with one line of code.

![A default matplotlib figure scaled into an IEEE column next to the same figure made with latex-plot-styles](https://raw.githubusercontent.com/tobiweisss/latex-plot-styles/main/docs/images/comparison.png)

A default matplotlib figure is 6.4 inches wide. Scaled into a 3.5 inch column, its text shrinks to about 5.5pt and
its font doesn't match the paper. `latex-plot-styles` creates the figure at the size it is printed at, with
the document's font and 8pt text.

## Features

- **Presets for common document classes:** IEEE, ACM, Springer LNCS, Elsevier, `article`, `beamer` and a thesis
  layout, with text dimensions measured in LaTeX
- **Figure sizes** for one column, both columns, fractions of the width, subplot grids and any aspect ratio, saved
  at exactly that size
- **LaTeX text rendering** with the document's font, and an automatic fallback with a similar font if LaTeX is not
  installed
- **Colorblind-safe palettes** (Okabe-Ito, Paul Tol) and optional line styles for grayscale printing
- **Reproducible output:** regenerated PDF and SVG files are byte-identical, so they don't show up as changes in git
- Tested on Python 3.10 to 3.15, matplotlib 3.6+, with and without LaTeX

## Installation

```bash
pip install latex-plot-styles
# or
uv add latex-plot-styles
```

For text rendered by LaTeX, you also need a LaTeX installation, see [LaTeX](#latex). Without it, plots still work
with a similar font.

## Quick start

```python
import latex_plot_styles as lps

with lps.style("ieee"):
    fig, ax = lps.subplots()  # one column of an IEEE paper
    ax.plot([1, 2, 3], [1, 4, 9], label=r"$x^2$")
    ax.set_xlabel(r"time $t$ in s")
    ax.legend()
    lps.savefig("figure.pdf")
```

```latex
\includegraphics{figure.pdf}  % no width=..., the figure already has the right size
```

- `lps.style(...)` applies a style inside the `with` block and restores all matplotlib settings afterwards.
  `lps.set_style(...)` applies it for the rest of the script instead. Both start from your matplotlibrc defaults,
  so matplotlib settings changed before are discarded: make your own tweaks after `set_style` or inside the block.
- `lps.subplots(nrows, ncols, ...)` works like `plt.subplots`, sized for the active style (the `thesis` preset if
  none is set). `config=` selects another preset.
- `lps.savefig(path)` saves the current figure at exactly that size and without a creation date.

To use the settings with your own matplotlib code, `lps.rc_params(...)` returns them as a dict:

```python
with mpl.rc_context(lps.rc_params("ieee")):
    ...
```

## Figure sizes

In two-column documents, figures are one column wide by default. `span="text"` spans both columns (`figure*`),
`fraction` takes a part of the width, and more rows make the figure taller:

```python
with lps.style("ieee"):
    fig, ax = lps.subplots(span="text")  # figure* across both columns
    fig, ax = lps.subplots(fraction=0.5)  # half a column, e.g. two figures side by side
    fig, axes = lps.subplots(2, 1)  # two rows of subplots, twice as tall
    fig, ax = lps.subplots(aspect=0.3)  # wide, e.g. a time series
```

Each subplot is shaped by the golden ratio (height = 0.618 × width) unless you pass another `aspect`. The height is
capped at the text height, with a warning, as the subplots then get flatter than requested. `aspect` shapes the
figure, not the axes, as labels take part of the space. For exactly square axes, e.g. a heatmap or a confusion
matrix, also fix the axes' shape:

```python
with lps.style("ieee"):
    fig, ax = lps.subplots(aspect=1)
    ax.imshow(confusion_matrix)
    ax.set_box_aspect(1)
```

To use plain matplotlib instead, get the size with `lps.get_size`, which takes the same arguments:

```python
# layout="constrained" keeps the exact size outside a style, too
fig, ax = plt.subplots(figsize=lps.get_size("ieee", span="text"), layout="constrained")
fig, axes = plt.subplots(2, 1, figsize=lps.get_size("ieee", nrows=2), layout="constrained")
```

If you only know a width in pt, pass it directly: `lps.get_size(width=400)`. The config, `span` and the height limit
are then ignored.

Figures created while a style is active use matplotlib's
[constrained layout](https://matplotlib.org/stable/users/explain/axes/constrainedlayout_guide.html), which fits
all labels into the figure, so `lps.savefig` writes files of exactly this size. Figures without a layout engine are
cropped to their content instead (`bbox_inches="tight"`), so their size depends on the labels. That is the case for
figures created outside a style or with `layout="none"`, and after `fig.tight_layout()`. To position subplots
yourself with `fig.subplots_adjust`, which constrained layout ignores, create the figure with `layout="none"`.

## Presets

| Preset | Document class | Font |
|---|---|---|
| `thesis` (default) | custom thesis layout (A4, 455pt text width) | Palatino |
| `article` | `\documentclass[a4paper,10pt]{article}` | Computer Modern |
| `ieee` | `\documentclass[conference]{IEEEtran}` (two columns) | Times |
| `acm` | `\documentclass[sigconf]{acmart}` (two columns) | Linux Libertine |
| `lncs` | `\documentclass{llncs}` (Springer LNCS) | Computer Modern |
| `elsevier-preprint` | `\documentclass[preprint]{elsarticle}` (also `review`) | Computer Modern |
| `elsevier-1p` | `\documentclass[1p]{elsarticle}` | Computer Modern |
| `elsevier-3p` | `\documentclass[3p]{elsarticle}` | Computer Modern |
| `elsevier-3p-twocolumn` | `\documentclass[3p,twocolumn]{elsarticle}` | Computer Modern |
| `elsevier-5p` | `\documentclass[5p]{elsarticle}` (two columns) | Computer Modern |
| `beamer` | `\documentclass[aspectratio=169]{beamer}` | Computer Modern Sans |

Dimensions are measured with TeX Live 2025. All presets use 8pt text (10pt for `beamer`), which matches typical
caption sizes. All presets are in `lps.PRESETS`.

## Colors

All presets use seaborn's `deep` palette by default. `color_palette` also accepts these colorblind-safe palettes,
any seaborn palette name, or a list of colors:

![The colorblind-safe palettes](https://raw.githubusercontent.com/tobiweisss/latex-plot-styles/main/docs/images/palettes.png)

Sources: [Okabe & Ito](https://jfly.uni-koeln.de/color/), [Paul Tol](https://sronpersonalpages.nl/~pault/).
With `line_styles=True`, lines also cycle through solid, dashed, dotted, ... styles, so they stay distinguishable
when printed in grayscale:

```python
config = lps.PRESETS["ieee"].model_copy(update={"color_palette": "okabe-ito", "line_styles": True})
with lps.style(config):
    ...
```

The palettes are available as `lps.PALETTES`, e.g. to color other plot elements consistently.

## Your own document

Change single settings of a preset with `model_copy`, or create a `Config` from scratch. Only `width` and `height`
(in pt) are required, everything else has defaults:

```python
my_style = lps.PRESETS["ieee"].model_copy(update={"font_size": 9, "legend_fontsize": 7})
my_doc = lps.Config(width=418.25555, height=595.80026, latex_preamble=r"\usepackage{siunitx}")

with lps.style(my_doc):
    fig, ax = lps.subplots()
```

To get the dimensions of your document, add this to its body (after `\maketitle`, as some classes like `acmart`
only switch to two columns there), compile it and look for the values in the log:

```latex
\typeout{textwidth: \the\textwidth, columnwidth: \the\columnwidth, textheight: \the\textheight}
```

Set `column_width` only for two-column documents. `latex_preamble` is added to the LaTeX preamble used for the
plot's text, e.g. for font packages or `siunitx`; it is ignored without LaTeX.

## LaTeX

LaTeX is optional. With it, the plot's text is typeset by LaTeX in exactly the document's font. On Debian and
Ubuntu, install:

```bash
sudo apt install texlive-latex-extra texlive-fonts-recommended cm-super dvipng ghostscript
```

The `acm` preset additionally needs the Libertine fonts: `sudo apt install texlive-fonts-extra texlive-plain-generic`
(about 2 GB).

`use_tex` in the `Config` controls whether LaTeX is used:

| `use_tex` | LaTeX installed | LaTeX missing |
|---|---|---|
| `"auto"` (default) | uses LaTeX | warns and uses matplotlib's math rendering with a similar font (e.g. TeX Gyre Pagella or P052 for Palatino, if installed) |
| `True` | uses LaTeX | raises an error |
| `False` | matplotlib's math rendering | matplotlib's math rendering |

`lps.latex_available()` tells whether LaTeX was found.

**Troubleshooting:** if saving a figure fails with `latex was not able to process the following string`, the LaTeX
installation is incomplete. `lps.latex_available()` only checks for the `latex`, `dvipng` and `gs` programs, not for
LaTeX packages or fonts. Either install the packages listed above or set `use_tex=False`.

## Reproducible output

`lps.savefig` writes no creation date into PDF and SVG files and uses fixed SVG element IDs, so saving the same plot
again gives a byte-identical file. Two exceptions, both caused by matplotlib: EPS files always contain the current
time, and PDFs rendered with LaTeX (`use_tex`) differ between runs because of how matplotlib embeds the LaTeX fonts.

## Development

```bash
uv sync                    # create the environment with all dev tools
uv run pytest              # run the tests
uvx pre-commit install     # optional: run ruff on every commit
```

CI also runs `ruff`, `ty check`, and the tests on Python 3.10 to 3.15, with the lowest supported dependency versions
and with a real LaTeX installation. The README images are generated with `uv run python docs/generate_images.py`
(needs LaTeX).

**Releasing** works through pull requests: bump the version with `uv version --bump minor` (or `patch`/`major`)
and rename the `Unreleased` section in `CHANGELOG.md` to the new version. CI checks that the version is not on PyPI
yet and has a changelog section. Merging the pull request publishes the version to PyPI, tags it and creates a
GitHub release (`.github/workflows/release.yml`). Running that workflow manually publishes the current version to
TestPyPI instead.

## Status

This started as a small side project for my master's thesis. It is tested in CI, but the API may still change before
version 1.0. Python 3.10 reached its end of life in October 2026; it is still supported, but support will be dropped
in a future release. See the [changelog](https://github.com/tobiweisss/latex-plot-styles/blob/main/CHANGELOG.md) for
changes between versions.

Bug reports and suggestions are welcome as [GitHub issues](https://github.com/tobiweisss/latex-plot-styles/issues).
Bug fixes, new features and presets for further document classes are welcome as pull requests.

## Acknowledgements

- The idea for this package and its figure size calculation come from Dr. Jack Walton's blog post
  [Plot publication-quality figures with matplotlib and LaTeX](https://jwalton.info/Embed-Publication-Matplotlib-Latex/).
- The colorblind-safe palettes are by [Masataka Okabe and Kei Ito](https://jfly.uni-koeln.de/color/) and
  [Paul Tol](https://sronpersonalpages.nl/~pault/).
- Built on [matplotlib](https://matplotlib.org/) and [seaborn](https://seaborn.pydata.org/).

## License

[MIT](https://github.com/tobiweisss/latex-plot-styles/blob/main/LICENSE)
