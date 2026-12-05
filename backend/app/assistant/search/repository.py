"""La búsqueda híbrida en SQL (db.md §4.2): filtros en negocio, y en rag significado y palabras combinados con RRF."""

import psycopg
from pgvector import Vector
from pgvector.psycopg import register_vector_async

from .errors import SearchUnavailable
from .models import FabricMatch, SearchFilters, Section

RRF_K = 60
CONNECT_TIMEOUT_SECONDS = 5

# El puesto es de la tela, según su mejor sección: así no gana la que tiene más secciones coincidentes.
_RANKING = """
WITH telas AS (
    SELECT t.id, t.nombre FROM negocio.telas t
    WHERE (NOT %(pet_friendly)s OR t.apto_mascotas)
      AND (NOT %(outdoor)s OR t.apto_exterior)
      AND (NOT %(stain_resistant)s OR t.antimanchas)
      AND (NOT %(water_repellent)s OR t.repelente_agua)
      AND (%(use)s::text IS NULL OR EXISTS (
            SELECT 1 FROM negocio.tela_usos tu JOIN negocio.usos u ON u.id = tu.uso_id
            WHERE tu.tela_id = t.id AND u.nombre = %(use)s))
      -- Color y precio se exigen sobre una misma variante a la venta.
      AND EXISTS (
            SELECT 1 FROM negocio.variantes v JOIN negocio.colores c ON c.id = v.color_id
            WHERE v.tela_id = t.id AND v.activo
              AND (%(color_family)s::text IS NULL OR c.familia = %(color_family)s)
              AND (%(max_price)s::numeric IS NULL OR v.precio_metro <= %(max_price)s::numeric))
),
fragmentos AS (
    SELECT f.tela_id, f.embedding, f.tsv FROM rag.fragmentos f JOIN telas ON telas.id = f.tela_id
    WHERE f.embedding IS NOT NULL
),
por_significado AS (
    SELECT tela_id, row_number() OVER (ORDER BY min(embedding <=> %(vector)s), tela_id) AS puesto
    FROM fragmentos GROUP BY tela_id
),
-- plainto_tsquery exige todas las palabras; con frases de cliente basta con que coincida alguna.
palabras AS (SELECT replace(plainto_tsquery('spanish', %(query)s)::text, '&', '|')::tsquery AS consulta),
por_palabras AS (
    SELECT tela_id, row_number() OVER (ORDER BY max(ts_rank(tsv, consulta)) DESC, tela_id) AS puesto
    FROM fragmentos, palabras WHERE tsv @@ consulta GROUP BY tela_id
)
SELECT telas.id, telas.nombre,
       (1.0 / (%(k)s + s.puesto) + coalesce(1.0 / (%(k)s + p.puesto), 0))::float8 AS puntaje,
       s.puesto, p.puesto
FROM por_significado s
JOIN telas ON telas.id = s.tela_id
LEFT JOIN por_palabras p ON p.tela_id = s.tela_id
ORDER BY puntaje DESC, s.puesto
LIMIT %(limit)s
"""
_SECTIONS = """
SELECT seccion, contenido FROM rag.fragmentos
WHERE tela_id = %s AND embedding IS NOT NULL ORDER BY embedding <=> %s
"""


async def _sections(conn: psycopg.AsyncConnection, fabric_id: int, vector: Vector) -> list[Section]:
    cursor = await conn.execute(_SECTIONS, [fabric_id, vector])
    return [Section(name=name, content=content) for name, content in await cursor.fetchall()]


async def find_fabrics(
    database_url: str, embedding: list[float], query: str, filters: SearchFilters, limit: int
) -> list[FabricMatch]:
    vector = Vector(embedding)
    parameters = {**filters.model_dump(), "vector": vector, "query": query, "k": RRF_K, "limit": limit}
    try:
        async with await psycopg.AsyncConnection.connect(database_url, connect_timeout=CONNECT_TIMEOUT_SECONDS) as conn:
            await register_vector_async(conn)
            ranking = await (await conn.execute(_RANKING, parameters)).fetchall()
            return [
                FabricMatch(
                    fabric_id=fabric_id,
                    name=name,
                    score=score,
                    meaning_rank=meaning_rank,
                    word_rank=word_rank,
                    sections=await _sections(conn, fabric_id, vector),
                )
                for fabric_id, name, score, meaning_rank, word_rank in ranking
            ]
    except psycopg.Error as error:
        # Sin el mensaje de la librería: puede traer el servidor y el usuario.
        raise SearchUnavailable("No se pudo buscar en las fichas.") from error
