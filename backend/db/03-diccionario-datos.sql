-- usuario: carga

CREATE TABLE IF NOT EXISTS diccionario_datos.tablas (
    id          smallint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    esquema     text NOT NULL,
    nombre      text NOT NULL,
    descripcion text NOT NULL,
    -- Vacío hasta que `reembed` lo calcula, y de nuevo vacío si cambia el texto (ver los triggers).
    embedding   vector(1536),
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
    embedding       vector(1536),
    -- Cómo obtiene `reembed` los valores de ejemplo desde los datos; vacío si no se listan.
    modo_valores    text CHECK (modo_valores IN ('distintos', 'distintos_de_lista')),
    UNIQUE (tabla_id, nombre)
);

CREATE TABLE IF NOT EXISTS diccionario_datos.ejemplos (
    id            int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    pregunta      text NOT NULL,
    sql           text NOT NULL,
    tablas_usadas text[] NOT NULL,
    embedding     vector(1536)
);

CREATE INDEX IF NOT EXISTS tablas_embedding_idx ON diccionario_datos.tablas USING hnsw (embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS columnas_embedding_idx ON diccionario_datos.columnas USING hnsw (embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS ejemplos_embedding_idx ON diccionario_datos.ejemplos USING hnsw (embedding vector_cosine_ops);

-- Bases creadas cuando el diccionario se cargaba desde archivos: mismo resultado que una base nueva, sin perder filas.
ALTER TABLE diccionario_datos.tablas ALTER COLUMN embedding DROP NOT NULL;
ALTER TABLE diccionario_datos.columnas ALTER COLUMN embedding DROP NOT NULL;
ALTER TABLE diccionario_datos.ejemplos ALTER COLUMN embedding DROP NOT NULL;
ALTER TABLE diccionario_datos.columnas
    ADD COLUMN IF NOT EXISTS modo_valores text CHECK (modo_valores IN ('distintos', 'distintos_de_lista'));

-- Como en rag: un vector calculado para un texto no sirve para otro. Si quien actualiza escribe también el vector en la
-- misma sentencia, se respeta.
CREATE OR REPLACE FUNCTION diccionario_datos.invalidar_embedding() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    NEW.embedding := NULL;
    RETURN NEW;
END;
$$;

-- El vector se compara como texto: pg_restore recrea los triggers sin `public` en la ruta y no hallaría su operador.
DROP TRIGGER IF EXISTS tablas_invalidar_embedding ON diccionario_datos.tablas;
CREATE TRIGGER tablas_invalidar_embedding
    BEFORE UPDATE OF esquema, nombre, descripcion ON diccionario_datos.tablas
    FOR EACH ROW
    WHEN ((OLD.esquema, OLD.nombre, OLD.descripcion) IS DISTINCT FROM (NEW.esquema, NEW.nombre, NEW.descripcion)
          AND NEW.embedding::text IS NOT DISTINCT FROM OLD.embedding::text)
    EXECUTE FUNCTION diccionario_datos.invalidar_embedding();

DROP TRIGGER IF EXISTS columnas_invalidar_embedding ON diccionario_datos.columnas;
CREATE TRIGGER columnas_invalidar_embedding
    BEFORE UPDATE OF nombre, tipo, descripcion, valores_ejemplo, sinonimos ON diccionario_datos.columnas
    FOR EACH ROW
    WHEN ((OLD.nombre, OLD.tipo, OLD.descripcion, OLD.valores_ejemplo, OLD.sinonimos)
              IS DISTINCT FROM (NEW.nombre, NEW.tipo, NEW.descripcion, NEW.valores_ejemplo, NEW.sinonimos)
          AND NEW.embedding::text IS NOT DISTINCT FROM OLD.embedding::text)
    EXECUTE FUNCTION diccionario_datos.invalidar_embedding();

-- El vector de un ejemplo sale solo de la pregunta: corregir su SQL no obliga a recalcularlo.
DROP TRIGGER IF EXISTS ejemplos_invalidar_embedding ON diccionario_datos.ejemplos;
CREATE TRIGGER ejemplos_invalidar_embedding
    BEFORE UPDATE OF pregunta ON diccionario_datos.ejemplos
    FOR EACH ROW
    WHEN (OLD.pregunta IS DISTINCT FROM NEW.pregunta AND NEW.embedding::text IS NOT DISTINCT FROM OLD.embedding::text)
    EXECUTE FUNCTION diccionario_datos.invalidar_embedding();
