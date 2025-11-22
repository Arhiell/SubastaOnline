# Punto de entrada ASGI (HTTP + WebSockets) para el proyecto.
import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter  # Router de protocolos
from channels.auth import AuthMiddlewareStack              # Permite usar user en WS
import subastas.routing                                    # Rutas WebSocket de la app

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'subastaonline.settings')

django_asgi_app = get_asgi_application()  # App ASGI de Django (HTTP tradicional)

# ProtocolTypeRouter decide qué hacer según el tipo de conexión (http / websocket)
application = ProtocolTypeRouter({
    "http": django_asgi_app,  # Para peticiones HTTP normales
    "websocket": AuthMiddlewareStack(
        URLRouter(
            subastas.routing.websocket_urlpatterns  # Rutas WebSocket de la app subastas
        )
    ),
})
