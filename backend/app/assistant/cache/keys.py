import re
import unicodedata


def normalize_key(text: str) -> str:
    """La clave de una pregunta: sin mayúsculas, tildes ni puntuación, y con los espacios en uno.

    «¿Qué telas ROJAS  tienen?» y «que telas rojas tienen» comparten clave. Nada más se «adivina»: dos frases
    con otras palabras son dos claves, aunque signifiquen lo mismo.
    """
    decomposed = unicodedata.normalize("NFKD", text.casefold())
    without_marks = "".join(char for char in decomposed if unicodedata.category(char) != "Mn")
    # Todo lo que no es letra, número o espacio (¿ ? ¡ ! , .) separa palabras igual que un espacio.
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", without_marks)).strip()
