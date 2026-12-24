import os

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pytest

import latex_plot_styles as lps
from latex_plot_styles import latex
from latex_plot_styles.matplotlib_style import _set_active_config

# Set in the CI job that installs LaTeX, so LaTeX tests fail instead of being skipped there.
REQUIRE_LATEX = os.environ.get("LPS_REQUIRE_LATEX") == "1"


@pytest.fixture(autouse=True)
def restore_rcparams():
    previous = _set_active_config(None)
    with matplotlib.rc_context():
        yield
    _set_active_config(previous)
    plt.close("all")


@pytest.fixture
def no_latex(monkeypatch):
    monkeypatch.setattr(latex.shutil, "which", lambda _: None)
    latex.latex_available.cache_clear()
    yield
    latex.latex_available.cache_clear()


@pytest.fixture
def fake_latex(monkeypatch):
    monkeypatch.setattr(latex.shutil, "which", lambda exe: f"/usr/bin/{exe}")
    latex.latex_available.cache_clear()
    yield
    latex.latex_available.cache_clear()


@pytest.fixture
def real_latex():
    latex.latex_available.cache_clear()
    if not lps.latex_available():
        if REQUIRE_LATEX:
            pytest.fail(f"LaTeX required but missing: {latex.missing_latex_executables()}")
        pytest.skip("LaTeX not installed")


def render_pdf(path, config=lps.PRESETS["thesis"]):
    """Render a small figure with text and math to ``path`` and check that a file was written."""
    fig, ax = plt.subplots(figsize=lps.get_size(config, fraction=0.5))
    ax.plot([-1, 0, 1, 2], [1, 0, 1, 4], label=r"$\alpha^2$")
    ax.set_xlabel(r"time $t$ in s, $\mathcal{L}$")
    ax.legend()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    assert path.stat().st_size > 0
