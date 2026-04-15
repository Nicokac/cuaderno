from django.shortcuts import render, redirect
from django.core.mail import send_mail
from django.conf import settings
from .forms import ContactoForm

def landing_view(request):
    if request.method == 'POST':
        form = ContactoForm(request.POST)
        if form.is_valid():
            contacto = form.save()
            # Enviar email
            send_mail(
                'Nuevo contacto interesado',
                f'Nombre: {contacto.nombre}\nWhatsApp: {contacto.whatsapp or "No proporcionado"}',
                settings.DEFAULT_FROM_EMAIL,
                ['autor@example.com'],  # Cambiar por email real
            )
            return render(request, 'landing.html', {'form': ContactoForm(), 'success': True})
    else:
        form = ContactoForm()
    return render(request, 'landing.html', {'form': form})
