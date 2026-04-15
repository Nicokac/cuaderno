from django.db import models
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
import fitz


class Contacto(models.Model):
    nombre = models.CharField(max_length=100)
    whatsapp = models.CharField(max_length=20, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre


class CuadernoPDF(models.Model):
    nombre = models.CharField(max_length=100, verbose_name='Nombre')
    archivo = models.FileField(upload_to='pdfs/', verbose_name='Archivo PDF')
    total_paginas = models.PositiveIntegerField(default=0, editable=False, verbose_name='Total de páginas')
    subido_en = models.DateTimeField(auto_now_add=True, verbose_name='Subido el')

    class Meta:
        verbose_name = 'PDF del cuaderno'
        verbose_name_plural = 'PDFs del cuaderno'
        ordering = ['-subido_en']

    def __str__(self):
        return self.nombre

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.archivo:
            try:
                doc = fitz.open(self.archivo.path)
                total = len(doc)
                doc.close()
                CuadernoPDF.objects.filter(pk=self.pk).update(total_paginas=total)
                self.total_paginas = total
            except Exception:
                pass


class CarruselPagina(models.Model):
    pdf = models.ForeignKey(CuadernoPDF, on_delete=models.CASCADE, verbose_name='PDF')
    numero_pagina = models.PositiveIntegerField(verbose_name='Número de página')
    imagen = models.FileField(upload_to='carrusel/', blank=True, editable=False, verbose_name='Imagen')
    caption = models.CharField(max_length=100, blank=True, verbose_name='Descripción')
    orden = models.PositiveIntegerField(default=0, verbose_name='Orden')
    activa = models.BooleanField(default=True, verbose_name='Activa')

    class Meta:
        verbose_name = 'Página del carrusel'
        verbose_name_plural = 'Páginas del carrusel'
        ordering = ['orden']

    def __str__(self):
        return f'Página {self.numero_pagina} — {self.pdf.nombre}'

    def clean(self):
        if self.pdf_id and self.numero_pagina:
            pdf = CuadernoPDF.objects.filter(pk=self.pdf_id).first()
            if pdf and pdf.total_paginas and not (1 <= self.numero_pagina <= pdf.total_paginas):
                raise ValidationError({
                    'numero_pagina': f'Debe ser un número entre 1 y {pdf.total_paginas}.'
                })

    def save(self, *args, **kwargs):
        try:
            old = CarruselPagina.objects.get(pk=self.pk)
            needs_extraction = (old.numero_pagina != self.numero_pagina or old.pdf_id != self.pdf_id)
        except CarruselPagina.DoesNotExist:
            needs_extraction = True

        if needs_extraction or not self.imagen:
            self._extract_imagen()

        super().save(*args, **kwargs)

    def _extract_imagen(self):
        try:
            doc = fitz.open(self.pdf.archivo.path)
            page_index = self.numero_pagina - 1
            if 0 <= page_index < len(doc):
                page = doc[page_index]
                pix = page.get_pixmap(matrix=fitz.Matrix(2.0, 2.0))
                img_bytes = pix.tobytes('jpeg')
                filename = f'pagina_{self.pdf.pk}_{self.numero_pagina}.jpg'
                self.imagen.save(filename, ContentFile(img_bytes), save=False)
            doc.close()
        except Exception:
            pass
