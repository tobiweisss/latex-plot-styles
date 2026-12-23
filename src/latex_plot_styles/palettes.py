"""Colorblind-safe color palettes and line styles for grayscale-friendly plots."""

# Okabe & Ito (2008), https://jfly.uni-koeln.de/color/
# Paul Tol's qualitative schemes, https://sronpersonalpages.nl/~pault/
PALETTES: dict[str, tuple[str, ...]] = {
    "okabe-ito": ("#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7", "#000000"),
    "tol-bright": ("#4477AA", "#EE6677", "#228833", "#CCBB44", "#66CCEE", "#AA3377", "#BBBBBB"),
    "tol-vibrant": ("#EE7733", "#0077BB", "#33BBEE", "#EE3377", "#CC3311", "#009988", "#BBBBBB"),
    "tol-muted": (
        "#CC6677",
        "#332288",
        "#DDCC77",
        "#117733",
        "#88CCEE",
        "#882255",
        "#44AA99",
        "#999933",
        "#AA4499",
    ),
    "tol-high-contrast": ("#004488", "#DDAA33", "#BB5566"),
}

# Cycled together with the colors when Config.line_styles is enabled.
LINE_STYLES: tuple[str | tuple[int, tuple[int, ...]], ...] = (
    "-",
    "--",
    ":",
    "-.",
    (0, (5, 1, 1, 1, 1, 1)),
    (0, (8, 2)),
)
