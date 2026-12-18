from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    ClienteViewSet,
    CategoriaServicioViewSet,
    VehiculoViewSet,
    OrdenTrabajoViewSet,
)

router = DefaultRouter()
router.register('clientes', ClienteViewSet, basename='cliente')
router.register('categorias', CategoriaServicioViewSet, basename='categoria')
router.register('vehiculos', VehiculoViewSet, basename='vehiculo')
router.register('ordenes', OrdenTrabajoViewSet, basename='orden')

urlpatterns = [
    path('', include(router.urls)),
]