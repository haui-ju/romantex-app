from enum import StrEnum


class Intent(StrEnum):
    """Lo que el cliente quiere lograr. Los valores son los de chat.ejecuciones.intencion (db.md), en español."""

    DATA_QUERY = "consulta"
    RECOMMENDATION = "recomendacion"
    CONTACT = "contacto"
    OFF_TOPIC = "fuera_de_tema"
