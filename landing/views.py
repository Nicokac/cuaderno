from django.shortcuts import render
from django.core.mail import send_mail
from django.conf import settings
from .forms import ContactoForm
from .models import CarruselPagina


def landing_view(request):
    paginas = CarruselPagina.objects.filter(activa=True).select_related('pdf').order_by('orden')

    if request.method == 'POST':
        form = ContactoForm(request.POST)
        if form.is_valid():
            contacto = form.save()
            send_mail(
                'Nuevo contacto interesado',
                f'Nombre: {contacto.nombre}\nWhatsApp: {contacto.whatsapp or "No proporcionado"}',
                settings.DEFAULT_FROM_EMAIL,
                ['kachuknm@gmail.com'],
            )
            return render(request, 'landing.html', {'form': ContactoForm(), 'success': True, 'paginas': paginas})
    else:
        form = ContactoForm()

    return render(request, 'landing.html', {'form': form, 'paginas': paginas})
