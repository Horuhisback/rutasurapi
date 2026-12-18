import re
from rest_framework import serializers
from .models import Cliente, CategoriaServicio, Vehiculo, OrdenTrabajo


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = ['id', 'rut', 'nombre', 'correo', 'telefono']

    def validate_rut(self, value):
        # Normaliza: mayúsculas y sin puntos (ej. 12.345.678-k -> 12345678-K)
        rut = value.strip().upper().replace('.', '')

        if ' ' in rut:
            raise serializers.ValidationError('El RUT no debe contener espacios.')
        if not re.fullmatch(r'\d{7,8}-[\dK]', rut):
            raise serializers.ValidationError(
                'Formato de RUT inválido. Debe ser como 12345678-5 (con guion verificador).'
            )

        # La unicidad se revisa sobre el RUT ya normalizado
        existe = Cliente.objects.filter(rut=rut)
        if self.instance:
            existe = existe.exclude(pk=self.instance.pk)
        if existe.exists():
            raise serializers.ValidationError('Ya existe un cliente con este RUT.')

        return rut


class CategoriaServicioSerializer(serializers.ModelSerializer):
    class Meta:
        model = CategoriaServicio
        fields = ['id', 'nombre', 'descripcion', 'activa']


class VehiculoSerializer(serializers.ModelSerializer):
    # Dato descriptivo de solo lectura, además del ID de la clave foránea
    propietario_nombre = serializers.CharField(
        source='propietario.nombre', read_only=True
    )

    class Meta:
        model = Vehiculo
        fields = [
            'id', 'patente', 'marca', 'modelo', 'anio',
            'propietario', 'propietario_nombre',
        ]

    def validate_anio(self, value):
        if value < 1960 or value > 2027:
            raise serializers.ValidationError(
                'El año debe estar entre 1960 y 2027.'
            )
        return value

    def validate_patente(self, value):
        # Normaliza a mayúsculas
        patente = value.strip().upper()

        if not patente.isalnum() or len(patente) < 6:
            raise serializers.ValidationError(
                'La patente debe tener al menos 6 caracteres alfanuméricos.'
            )

        existe = Vehiculo.objects.filter(patente=patente)
        if self.instance:
            existe = existe.exclude(pk=self.instance.pk)
        if existe.exists():
            raise serializers.ValidationError('Ya existe un vehículo con esta patente.')

        return patente

class OrdenTrabajoSerializer(serializers.ModelSerializer):
    # Datos descriptivos de solo lectura, además de los IDs de las claves foráneas
    vehiculo_patente = serializers.CharField(source='vehiculo.patente', read_only=True)
    categoria_nombre = serializers.CharField(source='categoria.nombre', read_only=True)

    class Meta:
        model = OrdenTrabajo
        fields = [
            'id', 'folio',
            'vehiculo', 'vehiculo_patente',
            'categoria', 'categoria_nombre',
            'diagnostico', 'costo_total', 'estado', 'fecha_creacion',
        ]
        read_only_fields = ['fecha_creacion']

    # Validación a nivel de campo
    def validate_costo_total(self, value):
        if value <= 0:
            raise serializers.ValidationError('El costo total debe ser mayor a 0.')
        return value

    # Validación a nivel de objeto (reglas que cruzan varios campos)
    def validate(self, attrs):
        # En un PATCH pueden faltar campos: se toma el valor actual de la orden
        if self.instance:
            categoria = attrs.get('categoria', self.instance.categoria)
            estado = attrs.get('estado', self.instance.estado)
            diagnostico = attrs.get('diagnostico', self.instance.diagnostico)
        else:
            categoria = attrs.get('categoria')
            estado = attrs.get('estado', OrdenTrabajo.Estado.INGRESADA)
            diagnostico = attrs.get('diagnostico', '')

        # Regla: no se permite una categoría inactiva
        if categoria is not None and not categoria.activa:
            raise serializers.ValidationError({
                'categoria': f'La categoría "{categoria.nombre}" está inactiva y no puede asociarse a una orden.'
            })

        # Regla de cierre: FINALIZADA exige diagnóstico de al menos 15 caracteres
        if estado == OrdenTrabajo.Estado.FINALIZADA and len(diagnostico.strip()) < 15:
            raise serializers.ValidationError({
                'diagnostico': 'Para registrar una orden como FINALIZADA, el diagnóstico debe tener al menos 15 caracteres.'
            })

        return attrs