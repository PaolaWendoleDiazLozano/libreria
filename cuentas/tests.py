# cuentas/tests.py
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import resolve, reverse  # nuevo

from .forms import FormularioCreacionUsuario  # nuevo
from .views import VistaRegistro  # nuevo


class PruebasUsuarioPersonalizado(TestCase):
    def test_crear_usuario(self):
        Usuario = get_user_model()
        usuario = Usuario.objects.create_user(
            username="ana",
            email="ana@ejemplo.mx",
            password="Clave-segura-2026",
        )
        self.assertEqual(usuario.username, "ana")
        self.assertEqual(usuario.email, "ana@ejemplo.mx")
        # Reto 3.2.3: comprobar que fecha_nacimiento sea None si no se indica
        self.assertIsNone(usuario.fecha_nacimiento)
        self.assertTrue(usuario.is_active)
        self.assertFalse(usuario.is_staff)
        self.assertFalse(usuario.is_superuser)

    def test_crear_superusuario(self):
        Usuario = get_user_model()
        admin = Usuario.objects.create_superuser(
            username="jefa",
            email="jefa@ejemplo.mx",
            password="Clave-segura-2026",
        )
        self.assertEqual(admin.username, "jefa")
        self.assertEqual(admin.email, "jefa@ejemplo.mx")
        self.assertTrue(admin.is_active)
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)


class PruebasRegistro(TestCase):  # nuevo
    def setUp(self):
        url = reverse("registro")
        self.respuesta = self.client.get(url)

    def test_plantilla_registro(self):
        self.assertEqual(self.respuesta.status_code, 200)
        self.assertTemplateUsed(self.respuesta, "registration/registro.html")
        self.assertContains(self.respuesta, "Registrarse")
        self.assertNotContains(self.respuesta, "Hola, ¿estás perdido?")

    def test_formulario_registro(self):
        formulario = self.respuesta.context.get("form")
        self.assertIsInstance(formulario, FormularioCreacionUsuario)
        self.assertContains(self.respuesta, "csrfmiddlewaretoken")
        self.assertContains(self.respuesta, "form-control")  # nuevo

    def test_url_resuelve_vista_registro(self):
        vista = resolve("/cuentas/registro/")
        self.assertEqual(vista.func.view_class, VistaRegistro)

    def test_registro_crea_usuario(self):
        respuesta = self.client.post(
            reverse("registro"),
            {
                "username": "lectora",
                "email": "lectora@ejemplo.mx",
                "password1": "Clave-segura-2026",
                "password2": "Clave-segura-2026",
            },
        )
        self.assertRedirects(respuesta, reverse("login"))
        usuario = get_user_model().objects.get(username="lectora")
        self.assertEqual(usuario.email, "lectora@ejemplo.mx")


# Reto 3.4: completar las pruebas de autenticación en PruebasSesion
class PruebasSesion(TestCase):  # Reto 3.4
    @classmethod
    def setUpTestData(cls):  # Reto 3.4
        cls.password = "Clave-segura-2026"
        cls.usuario = get_user_model().objects.create_user(
            username="ana",
            email="ana@ejemplo.mx",
            password=cls.password,
        )

    def test_plantilla_login(self):  # Reto 3.4: /cuentas/login/ usa registration/login.html
        respuesta = self.client.get("/cuentas/login/")
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "registration/login.html")

    def test_login_redirige_a_inicio(self):  # Reto 3.4: iniciar sesión redirige a inicio
        respuesta = self.client.post(
            "/cuentas/login/",
            {
                "username": self.usuario.username,
                "password": self.password,
            },
        )
        self.assertRedirects(respuesta, reverse("inicio"))

    def test_logout_get_405_y_post_redirige_a_inicio(self):  # Reto 3.4: GET 405 y POST redirige
        self.client.force_login(self.usuario)

        respuesta_get = self.client.get("/cuentas/logout/")
        self.assertEqual(respuesta_get.status_code, 405)

        respuesta_post = self.client.post("/cuentas/logout/")
        self.assertRedirects(respuesta_post, reverse("inicio"))

    def test_inicio_muestra_hola_con_sesion_y_no_sin_ella(self):  # Reto 3.4: "Hola" con/sin sesión
        url_inicio = reverse("inicio")

        respuesta_sin_sesion = self.client.get(url_inicio)
        self.assertNotContains(respuesta_sin_sesion, "Hola")

        self.client.force_login(self.usuario)
        respuesta_con_sesion = self.client.get(url_inicio)
        self.assertContains(respuesta_con_sesion, "Hola")