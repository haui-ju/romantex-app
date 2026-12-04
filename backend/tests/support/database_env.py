import os
import re
from dataclasses import dataclass
from pathlib import Path

import psycopg

BACKEND = Path(__file__).resolve().parents[2]
SQL_DIR = BACKEND / "db"
INFRA_ENV = BACKEND.parent / "infra" / "local" / ".env"
TEST_DATABASE = "romantex_test"
SCHEMAS = ("negocio", "rag", "diccionario_datos", "chat")
USERS = ("carga", "app", "sql_lector")


def _read_infra_env() -> dict[str, str]:
    if not INFRA_ENV.is_file():
        return {}
    pairs = (line.split("=", 1) for line in INFRA_ENV.read_text().splitlines() if re.match(r"^[A-Z_]+=", line))
    return {clave: value for clave, value in pairs}


@dataclass(frozen=True)
class DatabaseServer:
    host: str
    port: str
    passwords: dict[str, str]

    def url(self, user: str, base: str) -> str:
        return f"postgresql://{user}:{self.passwords[user]}@{self.host}:{self.port}/{base}"


def detect_server() -> DatabaseServer | None:
    env = _read_infra_env()
    passwords = {
        "admin": os.environ.get("DB_ADMIN_PASSWORD", env.get("DB_ADMIN_PASSWORD", "")),
        "carga": env.get("DB_CARGA_PASSWORD", ""),
        "app": env.get("DB_APP_PASSWORD", ""),
        "sql_lector": env.get("DB_SQL_LECTOR_PASSWORD", ""),
    }
    if not all(passwords.values()):
        return None
    server = DatabaseServer("127.0.0.1", env.get("DB_PORT", "5432"), passwords)
    try:
        with psycopg.connect(server.url("admin", "postgres"), connect_timeout=3):
            return server
    except psycopg.Error:
        return None


def prepare_test_database(server: DatabaseServer) -> None:
    with psycopg.connect(server.url("admin", "postgres"), autocommit=True) as conn:
        conn.execute(f"DROP DATABASE IF EXISTS {TEST_DATABASE} WITH (FORCE)")
        conn.execute(f"CREATE DATABASE {TEST_DATABASE}")
    with psycopg.connect(server.url("admin", TEST_DATABASE), autocommit=True) as conn:
        conn.execute("CREATE EXTENSION vector")


def drop_test_database(server: DatabaseServer) -> None:
    with psycopg.connect(server.url("admin", "postgres"), autocommit=True) as conn:
        conn.execute(f"DROP DATABASE IF EXISTS {TEST_DATABASE} WITH (FORCE)")


def reset_schemas(server: DatabaseServer) -> None:
    """Deja los cuatro esquemas vacíos y con el acceso que da infra/local/init/00-init.sh."""
    with psycopg.connect(server.url("admin", TEST_DATABASE), autocommit=True) as conn:
        for schema in SCHEMAS:
            conn.execute(f"DROP SCHEMA IF EXISTS {schema} CASCADE")
            conn.execute(f"CREATE SCHEMA {schema} AUTHORIZATION carga")
        conn.execute("GRANT USAGE ON SCHEMA negocio, rag, diccionario_datos, chat TO app")
        conn.execute("GRANT USAGE ON SCHEMA negocio TO sql_lector")


def user_of_file(file: Path) -> str:
    for line in file.read_text().splitlines()[:5]:
        match = re.match(r"-- usuario: *([a-z_]+)", line)
        if match:
            return match.group(1)
    return "carga"


def run_backend_sql(server: DatabaseServer) -> None:
    for file in sorted(SQL_DIR.glob("[0-9][0-9]-*.sql")):
        with psycopg.connect(server.url(user_of_file(file), TEST_DATABASE), autocommit=True) as conn:
            conn.execute(file.read_text())  # type: ignore[arg-type]  # SQL leído de un archivo del repositorio
