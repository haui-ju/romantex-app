import os
import re
from dataclasses import dataclass
from pathlib import Path

import psycopg
from psycopg import sql

BACKEND = Path(__file__).resolve().parents[2]
SQL_DIR = BACKEND / "db"
INFRA_ENV = BACKEND.parent / "infra" / "local" / ".env"
TEST_DATABASE = "romantex_test"
SCHEMAS = ("negocio", "rag", "diccionario_datos", "chat")


def _read_infra_env() -> dict[str, str]:
    if not INFRA_ENV.is_file():
        return {}
    pairs = (line.split("=", 1) for line in INFRA_ENV.read_text().splitlines() if re.match(r"^[A-Z_]+=", line))
    return {clave: value for clave, value in pairs}


@dataclass(frozen=True)
class DatabaseServer:
    host: str
    port: str
    users: dict[str, str]  # clave lógica (admin, carga, app, sql_lector) -> nombre real del usuario
    passwords: dict[str, str]  # clave lógica -> contraseña

    def url(self, role: str, base: str) -> str:
        return f"postgresql://{self.users[role]}:{self.passwords[role]}@{self.host}:{self.port}/{base}"


def _setting(name: str, infra_env: dict[str, str], default: str = "") -> str:
    """Prioridad: variable de entorno (CI), luego infra/local/.env (tu máquina), luego el valor por defecto."""
    return os.environ.get(name) or infra_env.get(name) or default


def detect_server() -> DatabaseServer | None:
    env = _read_infra_env()
    keys = ("admin", "carga", "app", "sql_lector")
    # Si el .env aún no define los usuarios, se usan los nombres de db.md (igual que la clave lógica).
    users = {key: _setting(f"DB_{key.upper()}_USER", env, key) for key in keys}
    passwords = {key: _setting(f"DB_{key.upper()}_PASSWORD", env) for key in keys}
    if not all(passwords.values()):
        return None
    server = DatabaseServer(_setting("DB_HOST", env, "127.0.0.1"), _setting("DB_PORT", env, "5432"), users, passwords)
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


def _quote(conn: psycopg.Connection, name: str) -> str:
    return sql.Identifier(name).as_string(conn)


def reset_schemas(server: DatabaseServer) -> None:
    """Deja los cuatro esquemas vacíos y con el acceso que da infra/local/init/00-init.sh."""
    carga, app, reader = (sql.Identifier(server.users[key]) for key in ("carga", "app", "sql_lector"))
    all_schemas = sql.SQL(", ").join(sql.Identifier(schema) for schema in SCHEMAS)
    with psycopg.connect(server.url("admin", TEST_DATABASE), autocommit=True) as conn:
        for schema in SCHEMAS:
            name = sql.Identifier(schema)
            conn.execute(sql.SQL("DROP SCHEMA IF EXISTS {} CASCADE").format(name))
            conn.execute(sql.SQL("CREATE SCHEMA {} AUTHORIZATION {}").format(name, carga))
        conn.execute(sql.SQL("GRANT USAGE ON SCHEMA {} TO {}").format(all_schemas, app))
        conn.execute(sql.SQL("GRANT USAGE ON SCHEMA negocio TO {}").format(reader))


def user_of_file(file: Path) -> str:
    for line in file.read_text().splitlines()[:5]:
        match = re.match(r"-- usuario: *([a-z_]+)", line)
        if match:
            return match.group(1)
    return "carga"


def substitute_role_variables(text: str, conn: psycopg.Connection, server: DatabaseServer) -> str:
    """Reemplaza las variables de psql :"app_user" de los SQL (psycopg no las entiende) por el nombre real del rol."""
    names = {f"{key}_user": server.users[key] for key in ("admin", "carga", "app", "sql_lector")}
    return re.sub(r':"(\w+)"', lambda match: _quote(conn, names[match.group(1)]), text)


def run_backend_sql(server: DatabaseServer) -> None:
    for file in sorted(SQL_DIR.glob("[0-9][0-9]-*.sql")):
        with psycopg.connect(server.url(user_of_file(file), TEST_DATABASE), autocommit=True) as conn:
            text = substitute_role_variables(file.read_text(), conn, server)
            conn.execute(text)  # type: ignore[arg-type]  # SQL leído de un archivo del repositorio
