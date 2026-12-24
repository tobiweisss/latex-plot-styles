import warnings

import pytest

import latex_plot_styles as lps
from latex_plot_styles import latex
from latex_plot_styles.latex import resolve_use_tex


def only_missing(*missing):
    return lambda exe: None if exe in missing else f"/usr/bin/{exe}"


def test_latex_available(fake_latex):
    assert lps.latex_available() is True


def test_latex_not_available(no_latex):
    assert lps.latex_available() is False


def test_each_executable_is_required(monkeypatch):
    for exe in latex.REQUIRED_EXECUTABLES:
        monkeypatch.setattr(latex, "_find_executable", only_missing(exe))
        assert lps.latex_available() is False
        assert latex.missing_latex_executables() == [exe]


def test_installing_latex_is_picked_up_without_restart(monkeypatch):
    monkeypatch.setattr(latex, "_find_executable", only_missing("dvipng"))
    assert lps.latex_available() is False
    monkeypatch.setattr(latex, "_find_executable", only_missing())
    assert lps.latex_available() is True


def test_false_never_uses_latex(fake_latex):
    assert resolve_use_tex(False) is False


@pytest.mark.parametrize("use_tex", [True, "auto"])
def test_latex_used_when_available(fake_latex, use_tex):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert resolve_use_tex(use_tex) is True


def test_true_without_latex_raises_with_hints(monkeypatch):
    monkeypatch.setattr(latex, "_find_executable", only_missing("dvipng", "gs"))
    with pytest.raises(RuntimeError, match=r"not found: dvipng, gs\..*sudo apt install.*use_tex=False"):
        resolve_use_tex(True)


def test_auto_without_latex_falls_back_with_warning(monkeypatch):
    monkeypatch.setattr(latex, "_find_executable", only_missing("latex"))
    with pytest.warns(UserWarning, match=r"LaTeX not found \(missing: latex\)") as record:
        assert resolve_use_tex("auto") is False
    assert record[0].filename == __file__


def test_false_without_latex_is_silent(no_latex):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert resolve_use_tex(False) is False
