from django.db import models

class Contacto(models.Model):
    nombre = models.CharField(max_length=100)
    whatsapp = models.CharField(max_length=20, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre
