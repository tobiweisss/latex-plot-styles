import pytest

from latex_plot_styles import latex


@pytest.fixture(autouse=True)
def clear_latex_cache():
    latex.missing_latex_requirements.cache_clear()
    yield
    latex.missing_latex_requirements.cache_clear()


@pytest.fixture
def all_executables(monkeypatch):
    monkeypatch.setattr(latex.shutil, "which", lambda exe: f"/usr/bin/{exe}")


def test_everything_installed(all_executables, monkeypatch):
    monkeypatch.setattr(latex, "_find_tex_files", lambda names: set(names))
    assert latex.missing_latex_requirements("Palatino") == ()
    assert latex.latex_available("Palatino")


def test_missing_executables_reported(monkeypatch):
    monkeypatch.setattr(latex.shutil, "which", lambda exe: None if exe == "dvipng" else f"/usr/bin/{exe}")
    monkeypatch.setattr(latex, "_find_tex_files", lambda names: set(names))
    assert latex.missing_latex_requirements() == ("dvipng",)
    assert not latex.latex_available()


def test_packages_not_checked_without_kpsewhich(monkeypatch):
    monkeypatch.setattr(latex.shutil, "which", lambda _: None)

    def fail(names):
        raise AssertionError("kpsewhich must not be called")

    monkeypatch.setattr(latex, "_find_tex_files", fail)
    assert latex.missing_latex_requirements() == latex.REQUIRED_EXECUTABLES


def test_font_package_checked_only_for_that_font(all_executables, monkeypatch):
    monkeypatch.setattr(latex, "_find_tex_files", lambda names: set(names) - {"mathpazo.sty"})
    assert latex.missing_latex_requirements("Palatino") == ("mathpazo.sty",)
    assert latex.missing_latex_requirements("palatino") == ("mathpazo.sty",)
    assert latex.missing_latex_requirements("DejaVu Serif") == ()


def test_missing_font_metrics_reported(all_executables, monkeypatch):
    monkeypatch.setattr(latex, "_find_tex_files", lambda names: set(names) - {"pplr7t.tfm", "zplmr7m.tfm"})
    assert latex.missing_latex_requirements("Palatino") == ("pplr7t.tfm", "zplmr7m.tfm")


def test_missing_base_package_reported(all_executables, monkeypatch):
    monkeypatch.setattr(latex, "_find_tex_files", lambda names: set(names) - {"type1ec.sty"})
    assert latex.missing_latex_requirements() == ("type1ec.sty",)


def test_find_tex_files_handles_missing_kpsewhich(monkeypatch):
    def raise_oserror(*args, **kwargs):
        raise FileNotFoundError

    monkeypatch.setattr(latex.subprocess, "run", raise_oserror)
    assert latex._find_tex_files(["type1cm.sty"]) == set()
