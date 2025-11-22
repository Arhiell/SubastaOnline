# admin.py - Registro de modelos en el panel de administración.
from django.contrib import admin
from .models import Subasta, Puja

# Admin para Subasta
@admin.register(Subasta)
class SubastaAdmin(admin.ModelAdmin):
    list_display = ('id', 'titulo', 'precio_base', 'precio_actual', 'activo', 'creador')
    list_display_links = ('titulo',)
    list_editable = ('activo',)
    list_filter = ('activo',)
    search_fields = ('titulo', 'creador__username')
    autocomplete_fields = ('creador',)
    fieldsets = (
        (None, {'fields': ('titulo', 'descripcion')}),
        ('Estado y precios', {'fields': ('precio_base', 'precio_actual', 'activo', 'deadline')}),
        ('Propietario', {'fields': ('creador',)}),
    )

    def save_model(self, request, obj, form, change):
        if not obj.creador_id:
            obj.creador = request.user
        if obj.activo:
            obj.deadline = None
        super().save_model(request, obj, form, change)

    class Media:
        js = ('subastas/admin_live.js',)

    actions = ('activar_subastas', 'cerrar_subastas')

    def activar_subastas(self, request, queryset):
        updated = queryset.update(activo=True, deadline=None)
        self.message_user(request, f"{updated} subastas activadas")

    activar_subastas.short_description = 'Marcar como activas'

    def cerrar_subastas(self, request, queryset):
        updated = queryset.update(activo=False)
        self.message_user(request, f"{updated} subastas cerradas")

    cerrar_subastas.short_description = 'Marcar como cerradas'

# Admin para Puja
@admin.register(Puja)
class PujaAdmin(admin.ModelAdmin):
    list_display = ('id', 'usuario', 'subasta', 'monto', 'timestamp')
    search_fields = ('usuario__username',)
    list_filter = ('subasta',)
    autocomplete_fields = ('usuario', 'subasta')
    readonly_fields = ('timestamp',)
