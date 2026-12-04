IMAGE_FIELDS = ("imagen_miniatura_url", "imagen_url")


def full_url(path: str, base: str) -> str:
    """Antepone la base de la CDN a una ruta relativa; deja intactas las URL completas."""
    if not base or path.startswith(("http://", "https://")):
        return path
    return f"{base}/{path}"


def prepare_row(table: str, row: dict[str, str], cdn_base_url: str) -> dict[str, str]:
    if table != "variantes":
        return row
    return {**row, **{field: full_url(row[field], cdn_base_url) for field in IMAGE_FIELDS}}
