import os
import re
from dataclasses import dataclass
from pathlib import Path

import psycopg

BACKEND = Path(__file__).resolve().parents[1]
SQL_DIR = BACKEND / "db"
ENV_INFRA = BACKEND.parent / "infra" / "local" / ".env"
BASE_PRUEBAS = "romantex_test"
ESQUEMAS = ("negocio", "rag", "diccionario_datos", "chat")
USUARIOS = ("carga", "app", "sql_lector")


def _leer_env_infra() -> dict[str, str]:
    if not ENV_INFRA.is_file():
        return {}
    pares = (linea.split("=", 1) for linea in ENV_INFRA.read_text().splitlines() if re.match(r"^[A-Z_]+=", linea))
    return {clave: valor for clave, valor in pares}


@dataclass(frozen=True)
class Servidor:
    host: str
    puerto: str
    claves: dict[str, str]

    def url(self, usuario: str, base: str) -> str:
        return f"postgresql://{usuario}:{self.claves[usuario]}@{self.host}:{self.puerto}/{base}"


def detectar_servidor() -> Servidor | None:
    env = _leer_env_infra()
    claves = {
        "admin": os.environ.get("DB_ADMIN_PASSWORD", env.get("DB_ADMIN_PASSWORD", "")),
        "carga": env.get("DB_CARGA_PASSWORD", ""),
        "app": env.get("DB_APP_PASSWORD", ""),
        "sql_lector": env.get("DB_SQL_LECTOR_PASSWORD", ""),
    }
    if not all(claves.values()):
        return None
    servidor = Servidor("127.0.0.1", env.get("DB_PORT", "5432"), claves)
    try:
        with psycopg.connect(servidor.url("admin", "postgres"), connect_timeout=3):
            return servidor
    except psycopg.Error:
        return None


def preparar_base_pruebas(servidor: Servidor) -> None:
    with psycopg.connect(servidor.url("admin", "postgres"), autocommit=True) as conn:
        conn.execute(f"DROP DATABASE IF EXISTS {BASE_PRUEBAS} WITH (FORCE)")
        conn.execute(f"CREATE DATABASE {BASE_PRUEBAS}")
    with psycopg.connect(servidor.url("admin", BASE_PRUEBAS), autocommit=True) as conn:
        conn.execute("CREATE EXTENSION vector")


def eliminar_base_pruebas(servidor: Servidor) -> None:
    with psycopg.connect(servidor.url("admin", "postgres"), autocommit=True) as conn:
        conn.execute(f"DROP DATABASE IF EXISTS {BASE_PRUEBAS} WITH (FORCE)")


def reiniciar_esquemas(servidor: Servidor) -> None:
    """Deja los cuatro esquemas vacíos y con el acceso que da infra/local/init/00-init.sh."""
    with psycopg.connect(servidor.url("admin", BASE_PRUEBAS), autocommit=True) as conn:
        for esquema in ESQUEMAS:
            conn.execute(f"DROP SCHEMA IF EXISTS {esquema} CASCADE")
            conn.execute(f"CREATE SCHEMA {esquema} AUTHORIZATION carga")
        conn.execute("GRANT USAGE ON SCHEMA negocio, rag, diccionario_datos, chat TO app")
        conn.execute("GRANT USAGE ON SCHEMA negocio TO sql_lector")


def usuario_del_archivo(archivo: Path) -> str:
    for linea in archivo.read_text().splitlines()[:5]:
        coincidencia = re.match(r"-- usuario: *([a-z_]+)", linea)
        if coincidencia:
            return coincidencia.group(1)
    return "carga"


def ejecutar_sql_backend(servidor: Servidor) -> None:
    for archivo in sorted(SQL_DIR.glob("[0-9][0-9]-*.sql")):
        with psycopg.connect(servidor.url(usuario_del_archivo(archivo), BASE_PRUEBAS), autocommit=True) as conn:
            conn.execute(archivo.read_text())
