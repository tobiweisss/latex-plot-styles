# Changelog

All notable changes to this project are documented here. Versions follow [Semantic Versioning](https://semver.org/);
before 1.0, minor versions may contain breaking changes.

## Unreleased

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
