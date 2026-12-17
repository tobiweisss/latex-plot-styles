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
import matplotlib.pyplot as plt

lps.set_style()
fig, ax = plt.subplots(1, 1, figsize=lps.get_size())
...
plt.savefig("your_fig.pdf", bbox_inches="tight")
```

## configure your own styles
To configure your own styles you have to create an object from class `Config` and give this config object to `lps.set_style(your_config_object)`

## warning
This started as a small side project to simplify generating plots for my master's thesis. It is tested in CI on Python 3.10 to 3.15, but the API may still change before version 1.0. Feel free to use and adapt it for your own stuff.

## changelog
**Unreleased**

- `use_tex="auto"` is the new default: uses LaTeX if installed, otherwise warns and falls back to matplotlib's math rendering (`use_tex=True` now raises an error if LaTeX is missing)
- new `lps.latex_available()`
- `get_size` caps the figure height at the text height of the config
- support for Python 3.10 to 3.15, matplotlib >= 3.6, seaborn >= 0.12, pydantic >= 2.0
- automated tests and CI

0.1.2 change default colors to seaborn dark<br>
0.1.1 fix typo in package name<br>
0.1.0 basic functionality for matplotlib styles<br>