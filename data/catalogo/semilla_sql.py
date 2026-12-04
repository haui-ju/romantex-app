"""Escribe la semilla en SQL: un INSERT por tabla que nunca pisa lo que ya está en la base."""
import re

from . import tablas as T

# La primera línea es la convención de backend/db/: dice con qué usuario de la base se ejecuta el archivo.
CABECERA = (
    "-- usuario: carga\n"
    "-- Semilla generada por `python -m catalogo generar`; no se edita a mano.\n"
    "-- Solo inserta: ejecutarla otra vez no modifica lo que ya está en la base, pero sí repone lo que se haya borrado.\n"
)
NUMERO = re.compile(r"\d+(\.\d+)?")


def literal(valor, columna):
    """El valor como literal SQL: texto entre comillas simples, números y booleanos sin ellas, vacío como NULL."""
    if valor is None:
        return "NULL"
    if isinstance(valor, bool):
        return "true" if valor else "false"
    if isinstance(valor, int):
        return str(valor)
    if columna in T.NUMERICAS:
        if not NUMERO.fullmatch(valor):
            raise ValueError(f"{columna}: «{valor}» no es un número")
        return valor
    return "'" + valor.replace("'", "''") + "'"


def _insert(nombre, filas):
    columnas = T.COLUMNAS[nombre]
    lineas = ",\n".join("  (" + ", ".join(literal(f[c], c) for c in columnas) + ")" for f in filas)
    return f"INSERT INTO {T.ESQUEMA[nombre]}.{nombre} ({', '.join(columnas)}) VALUES\n{lineas}\nON CONFLICT DO NOTHING;\n"


def texto_sql(tablas):
    """El texto de cada archivo SQL, sin escribirlo: así `validar` puede compararlo con el que hay en disco."""
    return {
        archivo: CABECERA + "".join("\n" + _insert(nombre, tablas[nombre]) for nombre in nombres)
        for archivo, nombres in T.ARCHIVOS_SQL.items()
    }


def escribir_sql(tablas, destino):
    destino.mkdir(parents=True, exist_ok=True)
    for archivo, texto in texto_sql(tablas).items():
        # Se escribe con "\n" y en UTF-8 sea cual sea el sistema, para que la salida sea idéntica byte a byte.
        with open(destino / archivo, "w", encoding="utf-8", newline="\n") as f:
            f.write(texto)
    return destino
