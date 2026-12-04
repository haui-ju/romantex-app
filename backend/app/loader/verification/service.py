from pathlib import Path

from ..database import connection
from ..dictionary.reader import DICTIONARY_DIR
from ..errors import VerificationFailed
from ..settings import LoaderSettings
from .comments import verify_comments
from .counts import verify_counts
from .embeddings import verify_embeddings
from .examples import verify_examples
from .permissions import verify_permissions


def verify(settings: LoaderSettings, dictionary_dir: Path = DICTIONARY_DIR) -> None:
    settings.require("loader_database_url", "sql_reader_database_url")
    with connection.connect(settings.loader_database_url) as conn:
        problems = [
            *verify_counts(conn, settings),
            *verify_embeddings(conn),
            *verify_permissions(conn, settings.app_user, settings.sql_reader_user),
            *verify_comments(conn, dictionary_dir),
            *verify_examples(conn, settings.sql_reader_database_url),
        ]
    if problems:
        raise VerificationFailed(problems)
