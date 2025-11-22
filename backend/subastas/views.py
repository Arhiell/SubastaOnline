# Vistas de la API REST para Subastas y Pujas.
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework import status
from .models import Subasta, Puja
from .serializers import SubastaSerializer, PujaSerializer
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.views import APIView
from django.utils import timezone
from datetime import timedelta

# Para enviar eventos a WebSockets
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

# LISTADO DE SUBASTAS (PÚBLICO)
class SubastaListAPIView(generics.ListAPIView):
    serializer_class = SubastaSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        from django.utils import timezone
        now = timezone.now()
        Subasta.objects.filter(activo=True, deadline__isnull=False, deadline__lte=now).update(activo=False)
        return Subasta.objects.filter(activo=True)

class SubastaRetrieveAPIView(generics.RetrieveAPIView):
    queryset = Subasta.objects.all()
    serializer_class = SubastaSerializer
    permission_classes = [permissions.AllowAny]

# CREAR PUJA (PRIVADO, JWT)
class PujaCreateAPIView(generics.CreateAPIView):
    # POST /api/pujas/ - Requiere token JWT válido. Valida que la puja sea mayor al precio_actual.
    queryset = Puja.objects.all()
    serializer_class = PujaSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        # Asigna automáticamente el usuario que hace la puja
        puja = serializer.save(usuario=self.request.user)

        # Actualizar precio_actual de la subasta correspondiente
        subasta = puja.subasta
        subasta.precio_actual = puja.monto
        subasta.deadline = timezone.now() + timedelta(seconds=15)
        subasta.save()

        # Notificar via WebSocket a todos los usuarios conectados
        layer = get_channel_layer()
        async_to_sync(layer.group_send)(
            f"subasta_{subasta.id}",
            {
                "type": "enviar_actualizacion_puja",
                "precio_actual": str(subasta.precio_actual),
                "ganador": puja.usuario.username,
                "deadline": subasta.deadline.isoformat(),
            }
        )

# CREAR REGISTRO DE USUARIO (CLIENTE)
class RegisterAPIView(APIView):
    """Registro de nuevos usuarios clientes."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")

        if User.objects.filter(username=username).exists():
            return Response({"error": "El usuario ya existe"}, status=400)

        user = User.objects.create_user(username=username, password=password)
        return Response({"msg": "Usuario creado correctamente"}, status=201)

# USUARIO ACTUAL (PRIVADO, JWT)
class MeAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response({"username": request.user.username})

