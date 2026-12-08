# paginas/views.py
from django.views.generic import TemplateView


class VistaInicio(TemplateView):
    template_name = "inicio.html"

# Temporal para el reto: segunda vista con otra plantilla
class VistaPrueba(TemplateView):
    template_name = "prueba.html"