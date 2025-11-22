# Serializadores para convertir modelos en JSON y validar datos.
from rest_framework import serializers
from .models import Subasta, Puja

# SERIALIZER: Subasta - (Para listar subastas públicamente)
class SubastaSerializer(serializers.ModelSerializer):
    creador_username = serializers.ReadOnlyField(source='creador.username')
    ganador_username = serializers.SerializerMethodField()
    class Meta:
        model = Subasta
        fields = [
            'id',
            'titulo',
            'descripcion',
            'precio_base',
            'precio_actual',
            'activo',
            'creador',
            'creador_username',
            'ganador_username',
            'deadline'
        ]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['ganador_username'] = self.get_ganador_username(instance)
        return data

    def get_ganador_username(self, obj):
        last = obj.pujas.order_by('-timestamp').first()
        return last.usuario.username if last else None


# SERIALIZER: Puja - (Validaciones y conversión de pujas)
class PujaSerializer(serializers.ModelSerializer):
    usuario = serializers.ReadOnlyField(source='usuario.username')  # autor automático

    class Meta:
        model = Puja
        fields = [
            'id',
            'usuario',
            'subasta',
            'monto',
            'timestamp'
        ]

    # Validación principal: el monto debe ser mayor al precio_actual de la subasta
    def validate(self, data):
        subasta = data['subasta']
        monto = data['monto']

        if monto <= subasta.precio_actual:
            raise serializers.ValidationError(
                "La puja debe ser mayor al precio actual."
            )

        return data
