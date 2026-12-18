from rest_framework.permissions import BasePermission, SAFE_METHODS


class AdminEscribeTecnicoLee(BasePermission):
    """Autenticados leen (GET); solo el administrador crea, edita o borra."""

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if request.method in SAFE_METHODS:
            return True
        return user.is_staff


class AdminTodoTecnicoSinBorrar(BasePermission):
    """Autenticados leen, crean y editan; solo el administrador borra."""

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if request.method == 'DELETE':
            return user.is_staff
        return True