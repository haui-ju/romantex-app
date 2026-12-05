-- usuario: carga

-- La ficha de cada tela, partida en secciones. Una fila por (tela, sección).
CREATE TABLE IF NOT EXISTS rag.fragmentos (
    id        int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    tela_id   smallint NOT NULL REFERENCES negocio.telas (id) ON DELETE CASCADE,
    seccion   text NOT NULL CHECK (seccion IN ('descripcion', 'usos', 'especificaciones', 'cuidado')),
    contenido text NOT NULL,
    -- Vacío hasta que `reembed` lo calcula, y de nuevo vacío si cambia el texto (ver el trigger).
    embedding vector(1536),
    tsv       tsvector GENERATED ALWAYS AS (to_tsvector('spanish', contenido)) STORED,
    UNIQUE (tela_id, seccion)
);

-- HNSW no indexa las filas con el vector vacío. El UNIQUE ya indexa por `tela_id`, así que no hace falta otro índice.
CREATE INDEX IF NOT EXISTS fragmentos_embedding_idx ON rag.fragmentos USING hnsw (embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS fragmentos_tsv_idx ON rag.fragmentos USING gin (tsv);

-- Un vector calculado para un texto no sirve para otro: si cambia el texto, el vector queda vacío y `reembed` lo
-- recalcula. Si quien actualiza cambia también el vector en la misma sentencia, se respeta (es el vector nuevo).
CREATE OR REPLACE FUNCTION rag.invalidar_embedding() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    NEW.embedding := NULL;
    RETURN NEW;
END;
$$;

-- El vector se compara como texto: pg_restore recrea los triggers sin `public` en la ruta y no hallaría su operador.
DROP TRIGGER IF EXISTS fragmentos_invalidar_embedding ON rag.fragmentos;
CREATE TRIGGER fragmentos_invalidar_embedding
    BEFORE UPDATE OF contenido ON rag.fragmentos
    FOR EACH ROW
    WHEN (OLD.contenido IS DISTINCT FROM NEW.contenido AND NEW.embedding::text IS NOT DISTINCT FROM OLD.embedding::text)
    EXECUTE FUNCTION rag.invalidar_embedding();
