from collections.abc import Awaitable, Callable

from .errors import ModerationUnavailable

# Recibe el texto y dice si el proveedor lo marcó; lanza cualquier error de red o de cuota.
Check = Callable[[str], Awaitable[bool]]


class ModerationService:
    """Decide si un mensaje se rechaza. No conoce al proveedor: recibe la función que lo consulta."""

    def __init__(self, check: Check) -> None:
        self._check = check

    async def is_flagged(self, text: str) -> bool:
        try:
            return await self._check(text)
        except Exception as error:
            # El texto del error propio no lleva datos de la petición; la causa queda solo en el encadenado.
            raise ModerationUnavailable("No se pudo moderar el mensaje.") from error
