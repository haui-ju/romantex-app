from . import catalogo, checkpointer, diccionario, embeddings, verificacion
from .config import Config
from .vectores import Vectorizador

ORDEN = ("catalogo", "embeddings", "diccionario", "checkpointer", "verificar")


def ejecutar(paso: str, config: Config, vectorizar: Vectorizador | None = None) -> None:
    if paso == "todo":
        for siguiente in ORDEN:
            ejecutar(siguiente, config, vectorizar)
        return
    if paso == "catalogo":
        catalogo.cargar(config)
        print("catalogo: cargado")
    elif paso == "embeddings":
        print(f"embeddings: {embeddings.calcular_embeddings(config, vectorizar)} fichas calculadas")
    elif paso == "diccionario":
        diccionario.cargar(config, vectorizar)
        print("diccionario: cargado")
    elif paso == "checkpointer":
        checkpointer.crear_tablas(config)
        print("checkpointer: tablas listas")
    elif paso == "verificar":
        verificacion.verificar(config)
        print("verificar: todo correcto")
