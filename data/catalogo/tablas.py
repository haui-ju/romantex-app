"""Las tablas de la semilla: sus columnas, su esquema y el archivo SQL donde se insertan."""

# Columnas de db.md §4.1 y §4.2, sin las que la base genera o calcula (en `fragmentos`: `id`, `embedding` y `tsv`).
COLUMNAS = {
    "tipos_tejido": ["id", "nombre", "descripcion"],
    "telas": ["id", "codigo", "nombre", "tipo_tejido_id", "gramaje_gm2", "ancho_cm", "martindale_ciclos", "solidez_luz",
              "repelente_agua", "antimanchas", "apto_mascotas", "apto_exterior", "lavado", "descripcion_corta"],
    "fibras": ["id", "nombre"],
    "tela_fibras": ["tela_id", "fibra_id", "porcentaje"],
    "usos": ["id", "nombre"],
    "tela_usos": ["tela_id", "uso_id"],
    "colores": ["id", "nombre", "familia", "hex", "tono"],
    "variantes": ["id", "sku", "tela_id", "color_id", "precio_metro", "stock_metros", "activo", "imagen_miniatura_url",
                  "imagen_url", "imagen_autor", "imagen_fuente_url", "imagen_licencia"],
    "fragmentos": ["tela_id", "seccion", "contenido"],
}  # fmt: skip

ESQUEMA = {tabla: "rag" if tabla == "fragmentos" else "negocio" for tabla in COLUMNAS}

# Archivo de cada grupo de tablas, en el orden que respeta las llaves foráneas: los fragmentos necesitan las telas.
ARCHIVOS_SQL = {
    "01-negocio.sql": ("tipos_tejido", "fibras", "usos", "colores", "telas", "tela_fibras", "tela_usos", "variantes"),
    "02-rag.sql": ("fragmentos",),
}
TABLAS = tuple(tabla for tablas in ARCHIVOS_SQL.values() for tabla in tablas)

# Columnas numéricas que las tablas en memoria guardan como texto con formato fijo (`12.30`); van sin comillas.
NUMERICAS = {"precio_metro", "stock_metros"}
