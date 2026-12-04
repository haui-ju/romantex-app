import pytest

from app.loader import __main__ as cli
from app.loader import steps
from app.loader.settings import LoaderSettings

from .support.fakes import FakeEmbedder

pytestmark = pytest.mark.integration


def test_all_runs_the_five_steps_and_ends_well(loader_settings, capsys):
    steps.run_step(steps.Step.ALL, loader_settings, FakeEmbedder())
    output = capsys.readouterr().out
    assert [line.split(":")[0] for line in output.splitlines()] == [step.value for step in steps.ORDER]
    assert "verificar: todo correcto" in output


def test_cli_returns_an_error_naming_the_missing_variable(monkeypatch, capsys):
    monkeypatch.delenv("DATABASE_URL_CARGA", raising=False)
    # Sin esto, backend/.env (si existe) aportaría la variable y el comando correría de verdad contra tu base.
    monkeypatch.setitem(LoaderSettings.model_config, "env_file", None)
    assert cli.main(["catalogo"]) == 2
    assert "DATABASE_URL_CARGA" in capsys.readouterr().err


def test_reembed_reports_how_many_fragments_it_computed(catalog_settings, capsys):
    steps.run_step(steps.Step.REEMBED, catalog_settings, FakeEmbedder())
    assert "reembed: 80 fragmentos calculados" in capsys.readouterr().out
    steps.run_step(steps.Step.REEMBED, catalog_settings, FakeEmbedder(), force=True)
    assert "reembed: 80 fragmentos calculados" in capsys.readouterr().out
