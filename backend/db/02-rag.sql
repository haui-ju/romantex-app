-- usuario: carga

CREATE TABLE IF NOT EXISTS rag.documentos (
    id      int PRIMARY KEY,
    tela_id smallint NOT NULL UNIQUE REFERENCES negocio.telas (id),
    titulo  text NOT NULL,
    hash    text NOT NULL
);

CREATE TABLE IF NOT EXISTS rag.fragmentos (
    id           int PRIMARY KEY,
    documento_id int NOT NULL REFERENCES rag.documentos (id) ON DELETE CASCADE,
    tela_id      smallint NOT NULL,
    seccion      text CHECK (seccion IN ('descripcion', 'usos', 'especificaciones', 'cuidado')),
    contenido    text NOT NULL,
    embedding    vector(1536) NOT NULL,
    tsv          tsvector GENERATED ALWAYS AS (to_tsvector('spanish', contenido)) STORED
);

CREATE INDEX IF NOT EXISTS fragmentos_embedding_idx ON rag.fragmentos USING hnsw (embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS fragmentos_tsv_idx ON rag.fragmentos USING gin (tsv);
CREATE INDEX IF NOT EXISTS fragmentos_tela_id_idx ON rag.fragmentos (tela_id);
