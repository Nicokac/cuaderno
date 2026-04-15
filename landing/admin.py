from django.contrib import admin
from django.utils.html import format_html
from .models import Contacto, CuadernoPDF, CarruselPagina


@admin.register(Contacto)
class ContactoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'whatsapp', 'created_at')


class CarruselPaginaInline(admin.TabularInline):
    model = CarruselPagina
    extra = 1
    fields = ('numero_pagina', 'caption', 'orden', 'activa', 'preview')
    readonly_fields = ('preview',)

    def preview(self, obj):
        if obj.pk and obj.imagen:
            return format_html(
                '<img src="{}" style="height:80px; border:1px solid #ddd; border-radius:2px;">',
                obj.imagen.url
            )
        return '—'
    preview.short_description = 'Vista previa'


@admin.register(CuadernoPDF)
class CuadernoPDFAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'total_paginas', 'subido_en')
    readonly_fields = ('total_paginas', 'subido_en')
    inlines = (CarruselPaginaInline,)
