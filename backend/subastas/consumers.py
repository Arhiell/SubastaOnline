# Consumer WebSocket para subastas (tiempo real).
# Se encarga de conexiones, grupos y envío/recepción de mensajes.
from channels.generic.websocket import AsyncWebsocketConsumer
import json
import asyncio
from django.utils import timezone
from .models import Subasta, Puja

class SubastaConsumer(AsyncWebsocketConsumer):
    """
    Consumer WebSocket para una subasta específica.
    Maneja conexión, unirse a grupos y recibir broadcast desde el backend.
    """

    async def connect(self):
        # Obtiene id_subasta desde la ruta del WS
        self.id_subasta = self.scope['url_route']['kwargs']['id_subasta']

        # Nombre del grupo WS
        self.group_name = f"subasta_{self.id_subasta}"

        # Unirse al grupo (para recibir eventos de pujas)
        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )

        # Aceptar conexión del cliente
        await self.accept()

    async def disconnect(self, close_code):
        # Al desconectar: quitar canal del grupo
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )

    async def receive(self, text_data=None, bytes_data=None):
        if text_data:
            await self.send(text_data=json.dumps({"ok": "recibido"}))

    async def enviar_actualizacion_puja(self, event):
        await self.send(text_data=json.dumps({
            "precio_actual": event["precio_actual"],
            "ganador": event["ganador"],
            "deadline": event.get("deadline")
        }))

        # Programar cierre automático si corresponde
        try:
            subasta = await self._get_subasta()
            if subasta.deadline:
                await self._schedule_deadline_check(subasta.deadline)
        except Exception:
            pass

    async def enviar_cierre(self, event):
        await self.send(text_data=json.dumps({
            "cerrada": True,
            "ganador": event.get("ganador")
        }))

    async def _get_subasta(self):
        from asgiref.sync import sync_to_async
        return await sync_to_async(Subasta.objects.get)(id=self.id_subasta)

    async def _schedule_deadline_check(self, deadline):
        # espera hasta el deadline y si no hubo una nueva puja (deadline no cambió), cierra
        await asyncio.sleep(max(0, (deadline - timezone.now()).total_seconds()))
        from asgiref.sync import sync_to_async
        def close_if_due():
            s = Subasta.objects.select_for_update().get(id=self.id_subasta)
            if s.activo and s.deadline and s.deadline <= timezone.now():
                s.activo = False
                s.save()
                # obtener último ganador
                last = Puja.objects.filter(subasta=s).order_by('-timestamp').first()
                ganador = last.usuario.username if last else None
                return ganador
            return None

        ganador = await sync_to_async(close_if_due)()
        if ganador is not None:
            await self.channel_layer.group_send(
                self.group_name,
                {"type": "enviar_cierre", "ganador": ganador}
            )
