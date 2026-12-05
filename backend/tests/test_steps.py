import pytest

from app.loader import __main__ as cli
from app.loader import steps
from app.loader.settings import LoaderSettings

from .support.fakes import FakeEmbedder
from .support.helpers import connect

pytestmark = pytest.mark.integration


def test_all_runs_every_step_and_ends_well(loader_settings, capsys):
    steps.run_step(steps.Step.ALL, loader_settings, FakeEmbedder())
    output = capsys.readouterr().out
    assert [line.split(":")[0] for line in output.splitlines()] == [step.value for step in steps.ORDER]
    assert "verificar: todo correcto" in output


def test_cli_returns_an_error_naming_the_missing_variable(monkeypatch, capsys):
    monkeypatch.delenv("DATABASE_URL_CARGA", raising=False)
    # Sin esto, backend/.env (si existe) aportaría la variable y el comando correría de verdad contra tu base.
    monkeypatch.setitem(LoaderSettings.model_config, "env_file", None)
    assert cli.main(["semilla"]) == 2
    assert "DATABASE_URL_CARGA" in capsys.readouterr().err


def test_reembed_reports_how_many_fragments_it_computed(catalog_settings, capsys):
    steps.run_step(steps.Step.REEMBED, catalog_settings, FakeEmbedder())
    assert "reembed: 80 embeddings calculados" in capsys.readouterr().out
    steps.run_step(steps.Step.REEMBED, catalog_settings, FakeEmbedder(), force=True)
    assert "reembed: 80 embeddings calculados" in capsys.readouterr().out


def test_a_second_all_does_not_seed_and_computes_no_vectors(loader_settings, capsys):
    steps.run_step(steps.Step.ALL, loader_settings, FakeEmbedder())
    capsys.readouterr()
    steps.run_step(steps.Step.ALL, loader_settings, FakeEmbedder())
    output = capsys.readouterr().out
    assert "semilla: la base ya tiene datos, no se ejecutó" in output
    assert "reembed: 0 embeddings calculados" in output
    assert "verificar: todo correcto" in output


def test_an_edited_price_survives_all(loader_settings, server):
    steps.run_step(steps.Step.ALL, loader_settings, FakeEmbedder())
    with connect(server) as conn:
        conn.execute("UPDATE negocio.variantes SET precio_metro = 777 WHERE sku = 'CHN-PRE-RUBI'")
    steps.run_step(steps.Step.ALL, loader_settings, FakeEmbedder())
    with connect(server) as conn:
        assert conn.execute("SELECT precio_metro FROM negocio.v_catalogo WHERE sku = 'CHN-PRE-RUBI'").fetchone() == (
            777,
        )


def test_an_edited_synonym_survives_all(loader_settings, server):
    steps.run_step(steps.Step.ALL, loader_settings, FakeEmbedder())
    with connect(server) as conn:
        conn.execute("UPDATE diccionario_datos.columnas SET sinonimos = ARRAY['mío'] WHERE nombre = 'sku'")
    steps.run_step(steps.Step.ALL, loader_settings, FakeEmbedder())
    with connect(server) as conn:
        row = conn.execute("SELECT sinonimos, embedding IS NULL FROM diccionario_datos.columnas WHERE nombre = 'sku'")
        assert row.fetchone() == (["mío"], False)
