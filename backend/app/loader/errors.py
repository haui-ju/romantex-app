"""Errores esperados de la carga: el comando los convierte en un mensaje y un código de salida."""


class IncompleteSettings(Exception):
    """Falta una variable de entorno obligatoria."""


class InvalidSource(Exception):
    """Falta un archivo de las semillas SQL."""


class InvalidEmbedding(Exception):
    """El servicio de embeddings devolvió una cantidad o dimensión inesperada."""


class VerificationFailed(Exception):
    """La verificación final encontró problemas; `problems` los lista."""

    def __init__(self, problems: list[str]) -> None:
        super().__init__(f"{len(problems)} problema(s)")
        self.problems = problems
