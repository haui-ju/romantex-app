from pathlib import Path

import psycopg
from pgvector import Vector

from ...database import connection
from ...errors import InvalidDictionary
from ...settings import LoaderSettings
from ..embeddings.batching import compute_embeddings
from ..embeddings.client import Embedder, openai_embedder
from . import comments, reader, repository, view_inspector
from .models import ColumnEntry, Embeddable, ExampleDefinition, ExampleEntry, TableDefinition, TableEntry


def build_columns(conn: psycopg.Connection, definition: TableDefinition) -> list[ColumnEntry]:
    real = view_inspector.table_columns(conn, definition.qualified_name)
    real_names = {name for name, _ in real}
    described_names = set(definition.columns)
    if real_names != described_names:
        raise InvalidDictionary(
            f"las columnas de {definition.qualified_name} y las del diccionario no coinciden: "
            f"faltan {sorted(real_names - described_names)}, sobran {sorted(described_names - real_names)}"
        )
    entries = []
    for name, type_ in real:
        column = definition.columns[name]
        values = (
            view_inspector.distinct_values(conn, definition.qualified_name, name, column.values)
            if column.values
            else None
        )
        entries.append(
            ColumnEntry(
                table=definition.qualified_name,
                name=name,
                type=type_,
                description=column.description,
                example_values=values,
                synonyms=column.synonyms or None,
            )
        )
    return entries


def build_examples(definitions: list[ExampleDefinition], tables: list[TableDefinition]) -> list[ExampleEntry]:
    # Sin `tables_used` se asume que el ejemplo usa todas las tablas descritas.
    default = [table.qualified_name for table in tables]
    return [
        ExampleEntry(question=e.question, sql=e.sql.strip(), tables_used=e.tables_used or default) for e in definitions
    ]


def fill_embeddings(rows: list[Embeddable], embed: Embedder) -> None:
    pending = [row for row in rows if row.embedding is None]
    if not pending:
        return
    vectors = compute_embeddings([row.embedding_text() for row in pending], embed)
    for row, vector in zip(pending, vectors, strict=True):
        row.embedding = Vector(vector)


def load_dictionary(
    settings: LoaderSettings, embed: Embedder | None = None, directory: Path = reader.DICTIONARY_DIR
) -> None:
    settings.require("loader_database_url", "openai_api_key", "embedding_model")
    embed = embed or openai_embedder(settings.openai_api_key, settings.embedding_model)
    # Se lee y valida todo el YAML antes de abrir la base: una definición inválida no escribe nada.
    definitions = reader.read_tables(directory)
    example_definitions = reader.read_examples(directory)
    with connection.connect(settings.loader_database_url) as conn:
        tables = [
            (TableEntry(schema_name=d.schema_name, name=d.name, description=d.description), build_columns(conn, d))
            for d in definitions
        ]
        examples = build_examples(example_definitions, definitions)
        for table, columns in tables:
            repository.recover_table_embeddings(conn, table, columns)
        repository.recover_example_embeddings(conn, examples)
        fill_embeddings([*(t for t, _ in tables), *(c for _, cols in tables for c in cols), *examples], embed)
        with conn.transaction():
            for table, columns in tables:
                repository.save_table(conn, table, columns)
                comments.apply_comments(conn, table, columns)
            repository.save_examples(conn, examples)
