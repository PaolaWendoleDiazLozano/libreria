# paginas/tests.py
from django.test import SimpleTestCase
from django.urls import resolve, reverse

from .views import VistaAcercaDe, VistaInicio  # nuevo


class PruebasPaginaInicio(SimpleTestCase):
    def setUp(self):
        # Resuelve la URL usando su nombre ("inicio") para no depender de una ruta fija
        self.url = reverse("inicio")
        self.respuesta = self.client.get(self.url)

    def test_url_existe_en_ubicacion_correcta(self):
        # Reto 3.3: al cambiar "" a "inicio/" en paginas/urls.py, "/" devuelve 404
        #respuesta_raiz = self.client.get("/")
        #self.assertEqual(respuesta_raiz.status_code, 404)
        self.assertEqual(self.respuesta.status_code, 200)

    def test_nombre_url_pagina_inicio(self):
        # Reto 3.3: sigue pasando al cambiar "" a "inicio/" si conservas name="inicio" en urls.py
        #self.assertEqual(self.url, "/inicio/")
        self.assertEqual(self.url, "/")
        self.assertEqual(self.respuesta.status_code, 200)

    def test_plantilla_pagina_inicio(self):
        self.assertTemplateUsed(self.respuesta, "inicio.html")
        self.assertTemplateUsed(self.respuesta, "_base.html")

    def test_contenido_pagina_inicio(self):
        self.assertContains(self.respuesta, "Página de inicio")

   # def test_html_pagina_inicio(self):
        # Reto 3.3: falla si agregas un segundo <h1>Página de inicio</h1> porque count=1 exige solo 1
       ## self.assertContains(
            ##self.respuesta, "<h1>Página de inicio</h1>", html=True, count=1
        #)
       #self.assertContains(self.respuesta, "<title>Inicio</title>", html=True)

    def test_contenido_incorrecto_pagina_inicio(self):
        self.assertNotContains(self.respuesta, "Hola, ¿estás perdido?")

    def test_url_resuelve_vista_inicio(self):
        vista = resolve("/")
        self.assertEqual(vista.func.view_class, VistaInicio)
        self.assertEqual(vista.url_name, "inicio")
        # Reto 3.3: falla si la ruta apunta a VistaPrueba o a otra clase distinta de VistaInicio
        #vista = resolve("/inicio/")
        #self.assertEqual(vista.func.view_class, VistaInicio)
        #self.assertEqual(vista.url_name, "inicio")


class PruebasPaginaAcercaDe(SimpleTestCase):  # nuevo
    def setUp(self):
        url = reverse("acerca_de")
        self.respuesta = self.client.get(url)

    def test_url_existe_en_ubicacion_correcta(self):
        respuesta = self.client.get("/acerca-de/")
        self.assertEqual(respuesta.status_code, 200)

    def test_plantilla_acerca_de(self):
        self.assertTemplateUsed(self.respuesta, "acerca_de.html")
        self.assertContains(self.respuesta, "<h1>Acerca de</h1>", html=True)

    def test_url_resuelve_vista_acerca_de(self):
        vista = resolve("/acerca-de/")
        self.assertEqual(vista.func.view_class, VistaAcercaDe)

    def test_archivos_estaticos(self):
        self.assertContains(self.respuesta, "bootstrap.min.css")
        self.assertContains(self.respuesta, "/static/css/base.css")
        self.assertContains(self.respuesta, "/static/js/base.js")
        self.assertContains(self.respuesta, "/static/img/logo.svg", count=2)
        self.assertContains(self.respuesta, "/static/img/favicon.ico", count=1)

    def test_pie_de_pagina_tiene_span_anio(self):
        # Reto 3.5: verifica que el pie de página contenga <span id="anio"></span>
        html = self.respuesta.content.decode("utf-8")
        inicio_footer = html.find("<footer")
        fin_footer = html.find("</footer>")

        self.assertNotEqual(inicio_footer, -1)
        self.assertNotEqual(fin_footer, -1)

        contenido_footer = html[inicio_footer:fin_footer]
        self.assertIn('<span id="anio"></span>', contenido_footer)