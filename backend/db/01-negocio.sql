-- usuario: carga

CREATE TABLE IF NOT EXISTS negocio.tipos_tejido (
    id          smallint PRIMARY KEY,
    nombre      text NOT NULL UNIQUE,
    descripcion text
);

CREATE TABLE IF NOT EXISTS negocio.telas (
    id                smallint PRIMARY KEY,
    codigo            text NOT NULL UNIQUE,
    nombre            text NOT NULL UNIQUE,
    tipo_tejido_id    smallint NOT NULL REFERENCES negocio.tipos_tejido (id),
    gramaje_gm2       int NOT NULL CHECK (gramaje_gm2 > 0),
    ancho_cm          int NOT NULL CHECK (ancho_cm > 0),
    martindale_ciclos int CHECK (martindale_ciclos >= 0),
    solidez_luz       smallint CHECK (solidez_luz BETWEEN 1 AND 8),
    repelente_agua    boolean NOT NULL DEFAULT false,
    antimanchas       boolean NOT NULL DEFAULT false,
    apto_mascotas     boolean NOT NULL DEFAULT false,
    apto_exterior     boolean NOT NULL DEFAULT false,
    lavado            text,
    descripcion_corta text NOT NULL
);

CREATE TABLE IF NOT EXISTS negocio.fibras (
    id     smallint PRIMARY KEY,
    nombre text NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS negocio.tela_fibras (
    tela_id    smallint NOT NULL REFERENCES negocio.telas (id) ON DELETE CASCADE,
    fibra_id   smallint NOT NULL REFERENCES negocio.fibras (id),
    porcentaje smallint NOT NULL CHECK (porcentaje BETWEEN 1 AND 100),
    PRIMARY KEY (tela_id, fibra_id)
);

CREATE TABLE IF NOT EXISTS negocio.usos (
    id     smallint PRIMARY KEY,
    nombre text NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS negocio.tela_usos (
    tela_id smallint NOT NULL REFERENCES negocio.telas (id) ON DELETE CASCADE,
    uso_id  smallint NOT NULL REFERENCES negocio.usos (id),
    PRIMARY KEY (tela_id, uso_id)
);

CREATE TABLE IF NOT EXISTS negocio.colores (
    id      smallint PRIMARY KEY,
    nombre  text NOT NULL UNIQUE,
    familia text NOT NULL,
    hex     char(7) NOT NULL CHECK (hex ~ '^#[0-9A-Fa-f]{6}$'),
    tono    text CHECK (tono IN ('claro', 'medio', 'oscuro'))
);

CREATE TABLE IF NOT EXISTS negocio.variantes (
    id                   int PRIMARY KEY,
    sku                  text NOT NULL UNIQUE,
    tela_id              smallint NOT NULL REFERENCES negocio.telas (id),
    color_id             smallint NOT NULL REFERENCES negocio.colores (id),
    precio_metro         numeric(8, 2) NOT NULL CHECK (precio_metro > 0),
    stock_metros         numeric(8, 1) NOT NULL CHECK (stock_metros >= 0),
    activo               boolean NOT NULL DEFAULT true,
    imagen_miniatura_url text NOT NULL,
    imagen_url           text NOT NULL,
    imagen_autor         text NOT NULL,
    imagen_fuente_url    text NOT NULL,
    imagen_licencia      text NOT NULL,
    UNIQUE (tela_id, color_id)
);

CREATE INDEX IF NOT EXISTS variantes_tela_id_idx ON negocio.variantes (tela_id);
CREATE INDEX IF NOT EXISTS variantes_color_id_idx ON negocio.variantes (color_id);
CREATE INDEX IF NOT EXISTS colores_familia_idx ON negocio.colores (familia);

CREATE OR REPLACE VIEW negocio.v_catalogo AS
SELECT
    v.id AS variante_id,
    v.sku,
    t.id AS tela_id,
    t.nombre AS tela,
    t.codigo AS codigo_tela,
    tt.nombre AS tipo_tejido,
    c.nombre AS color,
    c.familia,
    c.hex,
    c.tono,
    v.precio_metro,
    v.stock_metros,
    v.activo,
    (SELECT string_agg(tf.porcentaje || ' % ' || f.nombre, ', ' ORDER BY tf.porcentaje DESC, f.nombre)
       FROM negocio.tela_fibras tf JOIN negocio.fibras f ON f.id = tf.fibra_id
      WHERE tf.tela_id = t.id) AS fibras,
    (SELECT array_agg(u.nombre ORDER BY u.nombre)
       FROM negocio.tela_usos tu JOIN negocio.usos u ON u.id = tu.uso_id
      WHERE tu.tela_id = t.id) AS usos,
    t.gramaje_gm2,
    t.ancho_cm,
    t.martindale_ciclos,
    t.solidez_luz,
    t.repelente_agua,
    t.antimanchas,
    t.apto_mascotas,
    t.apto_exterior,
    t.lavado,
    t.descripcion_corta,
    v.imagen_miniatura_url,
    v.imagen_url
FROM negocio.variantes v
JOIN negocio.telas t ON t.id = v.tela_id
JOIN negocio.tipos_tejido tt ON tt.id = t.tipo_tejido_id
JOIN negocio.colores c ON c.id = v.color_id;
