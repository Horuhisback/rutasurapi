from django.db.models import ProtectedError
from rest_framework import viewsets, status
from rest_framework.response import Response

from .models import Cliente, CategoriaServicio, Vehiculo, OrdenTrabajo
from .permissions import AdminEscribeTecnicoLee, AdminTodoTecnicoSinBorrar
from .serializers import (
    ClienteSerializer,
    CategoriaServicioSerializer,
    VehiculoSerializer,
    OrdenTrabajoSerializer,
)


class BaseModelViewSet(viewsets.ModelViewSet):
    """ViewSet base: CRUD completo y borrado con respuesta JSON clara."""

    def destroy(self, request, *args, **kwargs):
        instancia = self.get_object()  # si no existe, DRF responde 404 en JSON
        try:
            instancia.delete()
        except ProtectedError:
            return Response(
                {'detail': 'No se puede eliminar: el registro tiene órdenes de trabajo asociadas.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(
            {'detail': 'Registro eliminado correctamente.'},
            status=status.HTTP_200_OK,
        )


class ClienteViewSet(BaseModelViewSet):
    queryset = Cliente.objects.all().order_by('id')
    serializer_class = ClienteSerializer
    permission_classes = [AdminEscribeTecnicoLee]


class CategoriaServicioViewSet(BaseModelViewSet):
    serializer_class = CategoriaServicioSerializer
    permission_classes = [AdminEscribeTecnicoLee]

    def get_queryset(self):
        queryset = CategoriaServicio.objects.all().order_by('id')
        # Filtro opcional: /api/categorias/?activa=true  o  ?activa=false
        activa = self.request.query_params.get('activa')
        if activa is not None:
            if activa.lower() in ('true', '1'):
                queryset = queryset.filter(activa=True)
            elif activa.lower() in ('false', '0'):
                queryset = queryset.filter(activa=False)
        return queryset


class VehiculoViewSet(BaseModelViewSet):
    queryset = Vehiculo.objects.select_related('propietario').order_by('id')
    serializer_class = VehiculoSerializer
    permission_classes = [AdminTodoTecnicoSinBorrar]


class OrdenTrabajoViewSet(BaseModelViewSet):
    queryset = OrdenTrabajo.objects.select_related('vehiculo', 'categoria').order_by('id')
    serializer_class = OrdenTrabajoSerializer
    permission_classes = [AdminTodoTecnicoSinBorrar]
