# cuentas/tests.py
import re
from urllib.parse import parse_qs, urlparse

from allauth.account.models import EmailAddress
from allauth.socialaccount.models import SocialApp
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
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
        cache.clear()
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
        self.assertRedirects(respuesta, reverse("account_email_verification_sent"))
        self.assertFalse(respuesta.wsgi_request.user.is_authenticated)
        usuario = get_user_model().objects.get(email="lectora@ejemplo.mx")
        self.assertEqual(usuario.username, "lectora")
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(
            mail.outbox[0].subject, "[Librería] Confirma tu correo electrónico"
        )
        self.assertEqual(mail.outbox[0].from_email, settings.DEFAULT_FROM_EMAIL)


class PruebasIngreso(TestCase):
    def setUp(self):
        usuario = get_user_model().objects.create_user(
            username="ana",
            email="ana@ejemplo.mx",
            password="Clave-segura-2026",
        )
        EmailAddress.objects.create(
            user=usuario, email=usuario.email, verified=True, primary=True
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

    def test_ingreso_sin_confirmar_no_entra(self):
        EmailAddress.objects.update(verified=False)
        respuesta = self.client.post(
            reverse("account_login"),
            {"login": "ana@ejemplo.mx", "password": "Clave-segura-2026"},
        )
        self.assertRedirects(respuesta, reverse("account_email_verification_sent"))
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


class PruebasCorreo(TestCase):
    def setUp(self):
        cache.clear()

    def enlace_del_correo(self):
        return re.search(r"http://testserver(\S+)", mail.outbox[-1].body).group(1)

    def test_confirmar_correo(self):
        self.client.post(
            reverse("account_signup"),
            {
                "email": "lectora@ejemplo.mx",
                "password1": "Clave-segura-2026",
                "password2": "Clave-segura-2026",
            },
        )
        enlace = self.enlace_del_correo()
        respuesta = self.client.get(enlace)
        self.assertContains(respuesta, "¿Confirmas que")
        respuesta = self.client.post(enlace)
        self.assertRedirects(respuesta, reverse("inicio"))
        self.assertTrue(respuesta.wsgi_request.user.is_authenticated)
        self.assertTrue(EmailAddress.objects.get(email="lectora@ejemplo.mx").verified)

    def test_enlace_invalido(self):
        respuesta = self.client.get(reverse("account_confirm_email", args=["xyz"]))
        self.assertContains(respuesta, "no es válido")

    # Reto 4.3: Email de autenticación - verificar página password_reset_done con "Revisa tu correo"
    def test_pagina_reinicio_contrasena_enviado(self):
        url = reverse("account_reset_password_done")
        respuesta = self.client.get(url)
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Revisa tu correo")

    def test_reiniciar_contrasena_correo_inexistente(self):
        respuesta = self.client.post(
            reverse("account_reset_password"),
            {"email": "noexiste@ejemplo.mx"},
        )
        self.assertRedirects(respuesta, reverse("account_reset_password_done"))
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].subject, "[Librería] Cuenta desconocida")

    def test_reiniciar_contrasena(self):
        usuario = get_user_model().objects.create_user(
            username="ana", email="ana@ejemplo.mx", password="Clave-vieja-2026"
        )
        EmailAddress.objects.create(
            user=usuario, email=usuario.email, verified=True, primary=True
        )
        respuesta = self.client.post(
            reverse("account_reset_password"), {"email": "ana@ejemplo.mx"}
        )
        self.assertRedirects(respuesta, reverse("account_reset_password_done"))
        self.assertEqual(mail.outbox[0].subject, "[Librería] Restablece tu contraseña")
        respuesta = self.client.get(self.enlace_del_correo(), follow=True)
        formulario = respuesta.redirect_chain[-1][0]
        respuesta = self.client.post(
            formulario,
            {
                "password1": "Clave-nueva-2026",
                "password2": "Clave-nueva-2026",
            },
        )
        self.assertRedirects(respuesta, reverse("account_reset_password_from_key_done"))
        usuario.refresh_from_db()
        self.assertTrue(usuario.check_password("Clave-nueva-2026"))