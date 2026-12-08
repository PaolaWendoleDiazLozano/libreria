# paginas/urls.py
from django.urls import path

from .views import  VistaAcercaDe, VistaInicio ##VistaPrueba

urlpatterns = [
     path("acerca-de/", VistaAcercaDe.as_view(), name="acerca_de"),  # nuevo
     path("", VistaInicio.as_view(), name="inicio"),

     # Temporal para el reto 3.3: cambiado de "" a "inicio/"
       # path("inicio/", VistaInicio.as_view(), name="inicio"),
    # Temporal para el reto 3.3: conectada VistaPrueba en lugar de VistaInicio
    #path("", VistaPrueba.as_view(), name="inicio"),

]