# latex-plot-styles

Makes matplotlib figures fit a LaTeX document: its text dimensions, fonts and font sizes.

## Language

### Describing a document

**Config**:
Everything the package knows about one target document: text dimensions (pt), font, font sizes, LaTeX use, colors.
_Avoid_: settings, options, profile

**Preset**:
A named **Config** for a common document class, e.g. `ieee` or `beamer`. Every preset is a **Config**; not every **Config** is a preset.
_Avoid_: template, theme

**Figure size**:
The width and height in inches a figure needs to be printed at its natural size in the document, derived from a **Config**.

**Palette**:
A named, ordered list of colors a **Config** uses for plotted lines.
_Avoid_: color scheme, colormap (a colormap maps values to colors, which is a different matplotlib concept)

### Applying a Config

**Style settings**:
The complete set of matplotlib rcParams one **Config** produces: the user's matplotlibrc defaults, overlaid with the **Config**'s style sheet and the package's own settings. Fully determined by the **Config**, so nothing from earlier code survives a **Style**. Returned by `lps.rc_params`.
_Avoid_: theme, style dict

**Style**:
Applying the **Style settings** of a **Config** to matplotlib, either for the rest of the session or inside a `with` block. Settings the user changed before are discarded; personal tweaks belong after it.
_Avoid_: theme, look

**Active Config**:
The **Config** whose **Style settings** were applied last; one per process, like matplotlib's own rcParams. Figure sizing uses it when no **Config** is given.
_Avoid_: current preset, global config

**LaTeX fallback**:
Rendering text with matplotlib's built-in math renderer and a similar font when a **Config** asks for LaTeX (`use_tex="auto"`) but none is installed.
_Avoid_: mathtext mode, no-tex mode

## Flagged ambiguities

- "style" is used for three things: a **Style** (this package), matplotlib's style sheets (`Config.stylesheet_name`, e.g. `seaborn-v0_8`), and matplotlib's `plt.style` module. In this project, **Style** always means applying a **Config**; say "style sheet" for matplotlib's files.

## Example dialogue

> **Dev:** If I call `set_style("ieee")` and then `set_style("beamer")`, can the IEEE fonts leak into the slides?
> **Domain expert:** No. Every **Style** starts from your matplotlibrc defaults, so after `set_style("beamer")` the settings are exactly beamer's **Style settings**. That also means a line width you set before `set_style` is gone; set it afterwards.
> **Dev:** And `lps.subplots()` after that sizes the figure for beamer?
> **Domain expert:** Yes, beamer is now the **Active Config**. Inside `with lps.style("ieee"):` the **Active Config** is IEEE, and after the block it's beamer again.
