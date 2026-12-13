# cuentas/tests.py
from urllib.parse import parse_qs, urlparse
from allauth.socialaccount.models import SocialApp  # nuevo
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import resolve, reverse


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


class PruebasRegistro(TestCase):
    def setUp(self):
        url = reverse("account_signup")
        self.respuesta = self.client.get(url)

    def test_plantilla_registro(self):
        self.assertEqual(self.respuesta.status_code, 200)
        self.assertTemplateUsed(self.respuesta, "account/signup.html")
        self.assertTemplateUsed(self.respuesta, "_base.html")
        self.assertContains(self.respuesta, "Registrarse")
        self.assertNotContains(self.respuesta, "Hola, ¿estás perdido?")

    def test_formulario_registro(self):
        self.assertContains(self.respuesta, "csrfmiddlewaretoken")
        self.assertContains(self.respuesta, "form-control")
        self.assertContains(self.respuesta, 'name="email"')
        self.assertNotContains(self.respuesta, 'name="username"')

    def test_url_registro(self):
        vista = resolve("/cuentas/signup/")
        self.assertEqual(vista.url_name, "account_signup")

    def test_registro_crea_usuario(self):
        respuesta = self.client.post(
            reverse("account_signup"),
            {
                "email": "lectora@ejemplo.mx",
                "password1": "Clave-segura-2026",
                "password2": "Clave-segura-2026",
            },
        )
        self.assertRedirects(respuesta, reverse("inicio"))
        usuario = get_user_model().objects.get(email="lectora@ejemplo.mx")
        self.assertEqual(usuario.username, "lectora")


class PruebasIngreso(TestCase):
    def setUp(self):
        get_user_model().objects.create_user(
            username="ana",
            email="ana@ejemplo.mx",
            password="Clave-segura-2026",
        )

    def test_ingreso_con_email(self):
        respuesta = self.client.post(
            reverse("account_login"),
            {"login": "ana@ejemplo.mx", "password": "Clave-segura-2026"},
        )
        self.assertRedirects(respuesta, reverse("inicio"))
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, "ana@ejemplo.mx")

    def test_ingreso_con_usuario_no_funciona(self):
        respuesta = self.client.post(
            reverse("account_login"),
            {"login": "ana", "password": "Clave-segura-2026"},
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertFalse(respuesta.wsgi_request.user.is_authenticated)


# Reto 4.1.1: Prueba unitaria de cierre de sesión mediante POST
class PruebasCierreSesion(TestCase):
    def setUp(self):
        self.email = "ana@ejemplo.mx"
        self.password = "Clave-segura-2026"
        get_user_model().objects.create_user(
            username="ana",
            email=self.email,
            password=self.password,
        )

    def test_cierre_sesion_post(self):
        self.client.login(login=self.email, password=self.password)
        respuesta = self.client.post(reverse("account_logout"))
        self.assertRedirects(respuesta, reverse("inicio"))
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertFalse(respuesta.wsgi_request.user.is_authenticated)


@override_settings(SOCIALACCOUNT_PROVIDERS={})
class PruebasRedesSociales(TestCase):
    proveedores = ["discord", "github", "gitlab", "google"]

    def test_sin_aplicaciones_no_hay_botones(self):
        respuesta = self.client.get(reverse("account_login"))
        self.assertNotContains(respuesta, "Continuar con")

    def test_botones_de_proveedores(self):
        for proveedor in self.proveedores:
            SocialApp.objects.create(
                provider=proveedor,
                name=proveedor,
                client_id="id-de-prueba",
                secret="secreto-de-prueba",
            )
        respuesta = self.client.get(reverse("account_login"))
        for nombre in ["Discord", "GitHub", "GitLab", "Google"]:
            self.assertContains(respuesta, f"Continuar con {nombre}")

    def test_github_redirige_al_proveedor(self):
        SocialApp.objects.create(
            provider="github",
            name="GitHub",
            client_id="id-de-prueba",
            secret="secreto-de-prueba",
        )
        respuesta = self.client.post(reverse("github_login"))
        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(
            respuesta["Location"].startswith("https://github.com/login/oauth/authorize")
        )
        self.assertIn("client_id=id-de-prueba", respuesta["Location"])
        self.assertIn("github%2Flogin%2Fcallback", respuesta["Location"])

    # Reto 4.1.2: Verificar que la redirección de Google incluya prompt=select_account
    @override_settings(
        SOCIALACCOUNT_PROVIDERS={
            "google": {
                "AUTH_PARAMS": {"prompt": "select_account"},
            }
        }
    )
    def test_google_redirige_con_prompt_select_account(self):
        SocialApp.objects.create(
            provider="google",
            name="Google",
            client_id="id-de-prueba",
            secret="secreto-de-prueba",
        )
        respuesta = self.client.post(reverse("google_login"))
        self.assertEqual(respuesta.status_code, 302)
        query_params = parse_qs(urlparse(respuesta["Location"]).query)
        self.assertEqual(query_params.get("prompt"), ["select_account"])

    # Reto 4.2: Variables de entorno - Google configurado vía APPS en SOCIALACCOUNT_PROVIDERS
    @override_settings(
        SOCIALACCOUNT_PROVIDERS={
            "google": {
                "APPS": [
                    {
                        "client_id": "client-id-falso-google",
                        "secret": "secreto-falso-google",
                        "key": "",
                    }
                ],
                "AUTH_PARAMS": {"prompt": "select_account"},
            }
        }
    )
    def test_google_redirige_con_apps_y_prompt_select_account(self):
        respuesta = self.client.post(reverse("google_login"))
        self.assertEqual(respuesta.status_code, 302)
        query_params = parse_qs(urlparse(respuesta["Location"]).query)
        self.assertEqual(query_params.get("client_id"), ["client-id-falso-google"])
        self.assertEqual(query_params.get("prompt"), ["select_account"])