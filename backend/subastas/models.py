# models.py - Modelos principales del sistema de subastas (Subasta, Puja).
# Basado en los requerimientos: SubastaOnline. 

from django.db import models
from django.contrib.auth.models import User  # Modelo User por defecto

# MODELO: Subasta (Artículo)
class Subasta(models.Model):
    titulo = models.CharField(max_length=120) # Nombre del artículo
    descripcion = models.TextField()  # Descripción textual del producto
    precio_base = models.DecimalField(max_digits=10, decimal_places=2) # Precio inicial establecido por el creador
    precio_actual = models.DecimalField(max_digits=10, decimal_places=2) # Precio actual que se actualiza con cada puja válida
    activo = models.BooleanField(default=True) # Indica si sigue activa o no
    creador = models.ForeignKey(User, on_delete=models.CASCADE) # Usuario creador (Admin)
    deadline = models.DateTimeField(null=True, blank=True) # Límite de tiempo para aceptar nuevas pujas

    # Meta opcional: ordenar por ID ascendente
    class Meta:
        ordering = ['id']

    def __str__(self):
        # Representación en el admin y shell
        return f"{self.titulo} - ${self.precio_actual}"


# MODELO: Puja (Oferta)
class Puja(models.Model):
    # Usuario que realiza la oferta
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    # Artículo al que pertenece esta puja
    subasta = models.ForeignKey(Subasta, on_delete=models.CASCADE, related_name='pujas')
    # Monto ofertado por el usuario
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    # Momento exacto de la oferta (automático)
    timestamp = models.DateTimeField(auto_now_add=True)

    # Orden de pujas: de más reciente a más antigua
    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"Puja de {self.usuario.username} - ${self.monto}"
