from django.views.generic import TemplateView
from django.utils.decorators import method_decorator
from django.contrib.auth.decorators import login_required
from servicios.models import Servicio
import json
from django.http import JsonResponse


@method_decorator(login_required, name='dispatch')
class CalendarView(TemplateView):
    template_name = 'servicios/calendar.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo'] = 'Calendario de Servicios'
        return context


def eventos_calendario(request):
    servicios = Servicio.objects.filter(tecnico__user=request.user)

    eventos = []
    for servicio in servicios:
        # Determinar la fecha a mostrar
        if servicio.validacion == 'reprogramado' and servicio.fecha_reprogramacion:
            fecha = servicio.fecha_reprogramacion
        else:
            fecha = servicio.fecha_programada if servicio.fecha_programada else servicio.fecha_solicitud

        # Determinar color según estado
        colores = {
            'en_proceso': '#3498db',
            'pausado': '#f39c12',
            'concluido': '#2ecc71',
            'cancelado': '#e74c3c',
            'reprogramado': '#9b59b6',
            'no_terminado': '#34495e',
            'no_atendido': '#95a5a6'
        }

        eventos.append({
            'id': servicio.id,
            'title': f"{servicio.folio} - {servicio.cliente.empresa}",
            'start': fecha.isoformat(),
            'color': colores.get(servicio.validacion, '#999999'),
            'extendedProps': {
                'estado': servicio.validacion,
                'equipo': servicio.equipo.nombre,
                'cliente': servicio.cliente.empresa,
                'tecnico': servicio.tecnico.nombre if servicio.tecnico else '',
                'descripcion': servicio.requerimientos_especiales
            }
        })

    return JsonResponse(eventos, safe=False)