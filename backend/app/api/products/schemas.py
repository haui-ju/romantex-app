"""Respuestas del catálogo. Las claves van en español, como las columnas de `negocio` (db.md §4)."""

from typing import Literal

from pydantic import BaseModel, ConfigDict


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Variant(_Model):
    sku: str
    color: str
    familia: str
    hex: str
    tono: str | None
    precio_metro: float
    moneda: str
    stock_metros: float
    imagen_miniatura_url: str
    imagen_url: str


class Fabric(_Model):
    codigo: str
    nombre: str
    tipo_tejido: str
    descripcion_corta: str
    usos: list[str]
    repelente_agua: bool
    antimanchas: bool
    apto_mascotas: bool
    apto_exterior: bool


class ListedFabric(Fabric):
    variantes: list[Variant]


class ProductsResponse(_Model):
    telas: list[ListedFabric]


class FabricDetail(Fabric):
    fibras: str | None
    gramaje_gm2: int
    ancho_cm: int
    martindale_ciclos: int | None
    solidez_luz: int | None
    lavado: str | None


class Credit(_Model):
    autor: str
    fuente_url: str
    licencia: str


class VariantDetail(Variant):
    credito: Credit


class OtherColor(_Model):
    sku: str
    color: str
    hex: str
    imagen_miniatura_url: str


class SheetSection(_Model):
    seccion: Literal["descripcion", "usos", "especificaciones", "cuidado"]
    texto: str


class ProductResponse(_Model):
    tela: FabricDetail
    variante: VariantDetail
    otros_colores: list[OtherColor]
    ficha: list[SheetSection]
