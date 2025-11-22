# Rutas para Loogin, Registro, Subastas y Pujas.
from django.urls import path
from .views import RegisterAPIView, MeAPIView
from .views import SubastaListAPIView, SubastaRetrieveAPIView, PujaCreateAPIView

urlpatterns = [
  path('register/', RegisterAPIView.as_view(), name='register'),
  path('me/', MeAPIView.as_view(), name='me'),
    path('subastas/', SubastaListAPIView.as_view(), name='subasta-list'),
    path('subastas/<int:pk>/', SubastaRetrieveAPIView.as_view(), name='subasta-detail'),
    path('pujas/', PujaCreateAPIView.as_view(), name='puja-create'),
]
