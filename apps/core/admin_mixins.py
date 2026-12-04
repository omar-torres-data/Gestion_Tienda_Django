class SoloLecturaAdmin:
    """
    Admin de solo lectura (Guía, paso A): se puede consultar pero no crear, editar ni borrar.
    Ventas, facturas, pagos, movimientos, turnos y consecutivos solo cambian por sus servicios,
    que validan las reglas y cuidan la numeración; así nadie se los salta desde /admin/.
    """

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
