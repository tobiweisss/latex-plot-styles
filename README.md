# latex-plot-styles
This project can be used to make plots created with matplotlib nicer. It simplifies the styling options by providing a nice default configuration for theses.

## setup
`latex-plot-styles` can be installed using pip:
```
pip install git+https://github.com/tobiweisss/latex-plot-styles.git
```
Supported versions: Python 3.10 to 3.15, matplotlib >= 3.6, seaborn >= 0.12, pydantic >= 2.0.

> **Note:** Python 3.10 reached its end of life in October 2026. It is still supported and tested here,
> but support will be dropped in a future release, at the latest once a dependency requires Python 3.11+.

### LaTeX (optional)
For text rendered by LaTeX (fonts identical to your document) you need a LaTeX installation. On Debian based systems the required packages can be installed using:
```
sudo apt install texlive-latex-extra texlive-fonts-recommended cm-super dvipng ghostscript
```
The `acm` preset additionally needs the Libertine fonts (`sudo apt install texlive-fonts-extra texlive-plain-generic`, about 2 GB).
Without LaTeX, plots still work: by default (`use_tex="auto"`) `latex-plot-styles` warns and falls back to matplotlib's
built-in math rendering with a similar font (e.g. TeX Gyre Pagella or P052 for Palatino, if installed).
Set `use_tex=True` in your `Config` to require LaTeX (raises an error if it is missing) or `use_tex=False` to never use it.
Use `lps.latex_available()` to check whether LaTeX was found.

If saving a figure fails with `latex was not able to process the following string`, your LaTeX installation is
incomplete (`lps.latex_available()` only checks for the `latex`, `dvipng` and `gs` programs, not for LaTeX packages or fonts).
Either install the packages listed above or set `use_tex=False` in your `Config`.

## usage
Instead of configuring the styles and sizes for all your plots you can just do
```Python
import latex_plot_styles as lps

with lps.style("ieee"):
    fig, ax = lps.subplots()  # sized for one column of the ieee preset
    ...
    lps.savefig("your_fig.pdf")
```
- `lps.style(...)` applies a style only inside the `with` block and restores all matplotlib settings afterwards.
  Use `lps.set_style(...)` instead to apply it for the rest of the script.
- `lps.subplots(nrows, ncols, ...)` works like `plt.subplots`, with the figure size taken from the active style
  (or the `thesis` preset if none is set). Pass `config=` to use another one, and `fraction`/`span` as for `get_size`.
- `lps.savefig(path)` saves the current figure with `bbox_inches="tight"` and without creation date, so regenerated
  PDF and SVG files are byte-identical. With LaTeX (`use_tex`), PDFs still differ between runs because of how
  matplotlib embeds the LaTeX fonts.

Without arguments, `style()`, `set_style()` and `get_size()` use the `thesis` preset. Use `get_size` directly
with plain matplotlib:
```Python
fig, ax = plt.subplots(1, 1, figsize=lps.get_size("ieee"))
```

In two-column documents, `get_size` returns the width of one column by default. Use `span="text"` for a figure
spanning both columns (`figure*`), and `fraction` for a part of the width, e.g. two figures side by side:
```Python
lps.get_size("ieee", span="text")  # figure* across both columns
lps.get_size("ieee", fraction=0.5)  # half a column
lps.get_size("ieee", subplots=(2, 1))  # two rows of subplots, twice as tall
```

## presets
Dimensions are measured with TeX Live 2025. All presets use 8pt text (10pt for `beamer`), which matches typical caption sizes.

| preset | document class | font |
|---|---|---|
| `thesis` | custom thesis layout (A4, 455pt text width) | Palatino |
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

## colors
Every preset uses seaborn's `deep` palette. `color_palette` also accepts these colorblind-safe palettes, any seaborn
palette name, or a list of colors:

| Palette | Colors | Source |
|---|---|---|
| `okabe-ito` | 8 | [Okabe & Ito](https://jfly.uni-koeln.de/color/) |
| `tol-bright` | 7 | [Paul Tol](https://sronpersonalpages.nl/~pault/) |
| `tol-vibrant` | 7 | Paul Tol |
| `tol-muted` | 9 | Paul Tol |
| `tol-high-contrast` | 3 | Paul Tol |

With `line_styles=True`, lines also cycle through solid, dashed, dotted, ... styles, so they stay distinguishable
when printed in grayscale:
```Python
lps.set_style(lps.PRESETS["ieee"].model_copy(update={"color_palette": "okabe-ito", "line_styles": True}))
```
The palettes are available as `lps.PALETTES`, e.g. to color other plot elements consistently.

## configure your own styles
Change single settings of a preset with `model_copy`, or create a `Config` from scratch. Only `width` and `height`
(in pt) are required, everything else has defaults:
```Python
my_style = lps.PRESETS["ieee"].model_copy(update={"font_size": 9, "legend_fontsize": 7})
my_doc = lps.Config(width=418.25555, height=595.80026, latex_preamble=r"\usepackage{siunitx}")

lps.set_style(my_doc)
fig, ax = plt.subplots(figsize=lps.get_size(my_doc))
```
To get the dimensions of your own document, add this to its body (after `\maketitle`, as some classes like
`acmart` only switch to two columns there), compile it and look for the values in the log:
```latex
\typeout{textwidth: \the\textwidth, columnwidth: \the\columnwidth, textheight: \the\textheight}
```
Set `column_width` only for two-column documents. `latex_preamble` is added to the LaTeX preamble used for the plot's
text, e.g. for font packages or `siunitx`; it is ignored without LaTeX.

## warning
This started as a small side project to simplify generating plots for my master's thesis. It is tested in CI on Python 3.10 to 3.15, but the API may still change before version 1.0. Feel free to use and adapt it for your own stuff.

## changelog
**Unreleased**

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

0.1.2 change default colors to seaborn dark<br>
0.1.1 fix typo in package name<br>
0.1.0 basic functionality for matplotlib styles<br>