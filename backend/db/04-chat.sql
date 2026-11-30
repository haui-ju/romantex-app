-- usuario: carga

CREATE TABLE IF NOT EXISTS chat.conversaciones (
    id         int PRIMARY KEY,
    usuario_id int NOT NULL,
    creado_en  timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS chat.mensajes (
    id              bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    conversacion_id int NOT NULL REFERENCES chat.conversaciones (id),
    rol             text NOT NULL CHECK (rol IN ('usuario', 'asistente')),
    partes          jsonb NOT NULL,
    creado_en       timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS mensajes_conversacion_creado_idx ON chat.mensajes (conversacion_id, creado_en);

CREATE TABLE IF NOT EXISTS chat.ejecuciones (
    mensaje_id       bigint PRIMARY KEY REFERENCES chat.mensajes (id) ON DELETE CASCADE,
    intencion        text NOT NULL CHECK (intencion IN ('consulta', 'recomendacion', 'contacto', 'fuera_de_tema')),
    sql_generado     text,
    sql_ok           boolean,
    reintentos       smallint NOT NULL DEFAULT 0 CHECK (reintentos BETWEEN 0 AND 2),
    telas_mostradas  int[] NOT NULL DEFAULT '{}',
    derivo_whatsapp  boolean NOT NULL DEFAULT false,
    desde_cache      boolean NOT NULL DEFAULT false,
    ms_primer_evento int,
    ms_total         int,
    modelo_respuesta text,
    tokens_entrada   int,
    tokens_salida    int,
    costo_usd        numeric(10, 6),
    error            text
);

INSERT INTO chat.conversaciones (id, usuario_id) VALUES (1, 1) ON CONFLICT (id) DO NOTHING;
