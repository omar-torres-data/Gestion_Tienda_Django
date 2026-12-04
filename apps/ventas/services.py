from django.db import transaction

from apps.ventas.exceptions import ConsecutivoNoExiste
from apps.ventas.models import Consecutivo


def siguiente_numero(prefijo: str) -> int:
    """
    Entrega el siguiente número del consecutivo (D-10), sin huecos ni repetidos.

    - Bloquea la fila del prefijo con select_for_update(): si dos cajeros cobran a la vez,
      el segundo espera a que el primero termine; nunca reciben el mismo número.
    - Debe llamarse DENTRO de la transacción del que la usa (el cobro). Si el cobro falla,
      el ROLLBACK deshace también el +1 y el número se vuelve a usar: no quedan huecos.
    """
    if not transaction.get_connection().in_atomic_block:
        raise RuntimeError("siguiente_numero() debe llamarse dentro de una transacción.")
    try:
        consecutivo = Consecutivo.objects.select_for_update().get(prefijo=prefijo)
    except Consecutivo.DoesNotExist:
        raise ConsecutivoNoExiste(f"No existe el consecutivo {prefijo}.")
    consecutivo.ultimo_numero += 1
    consecutivo.save(update_fields=["ultimo_numero"])
    return consecutivo.ultimo_numero


def formatear_numero(prefijo: str, numero: int) -> str:
    """Convierte prefijo y número en el texto que se imprime: ('V', 125) -> 'V-000125'."""
    return f"{prefijo}-{numero:06d}"
