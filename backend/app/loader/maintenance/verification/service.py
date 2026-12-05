from ...database import connection
from ...errors import VerificationFailed
from ...settings import LoaderSettings
from .dictionary import verify_dictionary
from .embeddings import verify_embeddings
from .examples import verify_examples
from .invariants import verify_invariants
from .permissions import verify_permissions


def verify(settings: LoaderSettings) -> None:
    settings.require("loader_database_url", "sql_reader_database_url")
    with connection.connect(settings.loader_database_url) as conn:
        problems = [
            *verify_invariants(conn),
            *verify_embeddings(conn),
            *verify_permissions(conn, settings.app_user, settings.sql_reader_user),
            *verify_dictionary(conn),
            *verify_examples(conn, settings.sql_reader_database_url),
        ]
    if problems:
        raise VerificationFailed(problems)
