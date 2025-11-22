# Define las rutas WebSocket de esta app.

from django.urls import path
from .consumers import SubastaConsumer  # Consumer WebSocket (lo definimos abajo)

# Lista de rutas WebSocket específicas para subastas
websocket_urlpatterns = [
    # Ruta WebSocket para conectarse a una subasta concreta por ID
    path('ws/subasta/<int:id_subasta>/', SubastaConsumer.as_asgi(), name='ws-subasta'),
]
