# Font sizes stay independently configurable

`Config` keeps five separate font size fields (`font_size`, `axes_labelsize`, `legend_fontsize`, `xtick_labelsize`, `ytick_labelsize`), even though every preset sets them to the same value. An architecture review suggested collapsing them into one `font_size` with optional overrides to shrink the `Config` interface. We decided against it: each text element must be configurable independently of the others, and five explicit fields state that more clearly than one value plus override rules.
