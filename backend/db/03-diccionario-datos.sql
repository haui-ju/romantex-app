-- usuario: carga

CREATE TABLE IF NOT EXISTS diccionario_datos.tablas (
    id          smallint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    esquema     text NOT NULL,
    nombre      text NOT NULL,
    descripcion text NOT NULL,
    embedding   vector(1536) NOT NULL,
    UNIQUE (esquema, nombre)
);

CREATE TABLE IF NOT EXISTS diccionario_datos.columnas (
    id              int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    tabla_id        smallint NOT NULL REFERENCES diccionario_datos.tablas (id) ON DELETE CASCADE,
    nombre          text NOT NULL,
    tipo            text NOT NULL,
    descripcion     text NOT NULL,
    valores_ejemplo text[],
    sinonimos       text[],
    embedding       vector(1536) NOT NULL,
    UNIQUE (tabla_id, nombre)
);

CREATE TABLE IF NOT EXISTS diccionario_datos.ejemplos (
    id            int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    pregunta      text NOT NULL,
    sql           text NOT NULL,
    tablas_usadas text[] NOT NULL,
    embedding     vector(1536) NOT NULL
);

CREATE INDEX IF NOT EXISTS tablas_embedding_idx ON diccionario_datos.tablas USING hnsw (embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS columnas_embedding_idx ON diccionario_datos.columnas USING hnsw (embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS ejemplos_embedding_idx ON diccionario_datos.ejemplos USING hnsw (embedding vector_cosine_ops);
