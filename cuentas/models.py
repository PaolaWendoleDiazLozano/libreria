# cuentas/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models

##reto 3.2.3
class UsuarioPersonalizado(AbstractUser):
    fecha_nacimiento = models.DateField(null=True, blank=True)