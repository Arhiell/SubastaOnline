# Rutas principales del proyecto (admin, API, autenticación JWT).
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.views.static import serve as static_serve
from rest_framework_simplejwt.views import (
    TokenObtainPairView,  # View para obtener access y refresh token
    TokenRefreshView,     # View para refrescar el access token
)

urlpatterns = [
    path('admin/', admin.site.urls),  # Panel de administración de Django

    # Endpoints de autenticación JWT
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # Rutas de la app "subastas" 
    path('api/', include('subastas.urls')),  
    path('frontend/<path:path>/', static_serve, {'document_root': settings.BASE_DIR.parent / 'frontend'}),
]
