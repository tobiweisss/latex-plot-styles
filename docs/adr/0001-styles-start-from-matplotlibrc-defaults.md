# Every Style starts from the matplotlibrc defaults

Applying a Config (`set_style`, `with lps.style(...)`) replaces all matplotlib settings with the Config's Style settings: the user's matplotlibrc defaults, overlaid with the Config's style sheet and the package's own settings. Settings changed earlier in the session are discarded. We chose this over layering on top of the current settings (the behavior up to 0.2.0) because layering made the result depend on what ran before: switching between Configs, especially with different style sheets, left settings behind, and every new setting needed manual "reset" code. Starting from matplotlibrc rather than matplotlib's built-in defaults keeps a user's deliberate personal configuration.

## Consequences

- Personal tweaks must come after `set_style` or inside the `with` block; a tweak made before is lost. This is documented in the README and changelog.
- Settings matplotlib never lets style sheets change (`backend`, `interactive`, ...) are left alone, so notebooks keep their inline backend. The package keeps a copy of matplotlib's non-public list of these settings, checked against matplotlib's by a test.
