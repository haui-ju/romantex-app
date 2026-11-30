from app.carga.__main__ import AYUDA, construir_parser


def test_lista_los_seis_pasos(capsys):
    construir_parser().print_help()
    ayuda = capsys.readouterr().out
    assert len(AYUDA) == 6
    assert all(paso in ayuda for paso in ("catalogo", "embeddings", "diccionario", "checkpointer", "verificar", "todo"))
