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

To use the full functionality you need a running LaTeX installation on your system. On Debian based systems this can be installed using:
```
sudo apt install texlive-full
```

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

# configure your own styles
To configure your own styles you have to create an object from class `Config` and give this config object to `lps.set_style(your_config_object)`

# warning
This started as a small side project to simplify generating plots for my master's thesis. It is tested in CI on Python 3.10 to 3.15, but the API may still change before version 1.0. Feel free to use and adapt it for your own stuff.

# changelog
0.1.2 change default colors to seaborn dark<br>
0.1.1 fix typo in package name<br>
0.1.0 basic functionality for matplotlib styles<br>