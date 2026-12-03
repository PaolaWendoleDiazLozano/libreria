# cuentas/admin.py
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin

from .forms import FormularioCambioUsuario, FormularioCreacionUsuario

UsuarioPersonalizado = get_user_model()


@admin.register(UsuarioPersonalizado)
class UsuarioPersonalizadoAdmin(UserAdmin):
    add_form = FormularioCreacionUsuario
    form = FormularioCambioUsuario
    model = UsuarioPersonalizado
    # Reto 3.2.3: se agregó "fecha_nacimiento" a la lista del administrador
    list_display = ["email", "username", "fecha_nacimiento", "is_superuser"]

    # Reto 3.2.3: opcional para mostrar y editar el campo dentro del formulario del admin
    fieldsets = UserAdmin.fieldsets + (
        ("Información adicional", {"fields": ("fecha_nacimiento",)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Información adicional", {"fields": ("fecha_nacimiento",)}),
    )