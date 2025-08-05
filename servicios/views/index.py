# servicios/views.py
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views import View
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from datetime import date
from servicios.models import Servicio
from django.db.models import Q



@method_decorator(login_required, name='dispatch')
class KanbanView(View):
    def get(self, request):
        # Obtener servicios del técnico actual con relaciones optimizadas
        servicios = Servicio.objects.filter(
            tecnico__user=request.user
        ).select_related('cliente', 'equipo', 'tecnico')

        # Obtener fecha actual
        hoy = date.today()
        mes_actual = hoy.month
        anio_actual = hoy.year

        # Filtrar servicios:
        # 1. Todos los que NO son cancelados/concluidos
        # 2. O los cancelados/concluidos del mes actual
        servicios = servicios.filter(
            Q(validacion__in=['en_proceso', 'pausado', 'reprogramado', 'no_terminado', 'no_atendido']) |
            Q(validacion__in=['cancelado', 'concluido'],
              fecha_terminacion__isnull=False,
              fecha_terminacion__month=mes_actual,
              fecha_terminacion__year=anio_actual)
        ).order_by('fecha_programada')

        # Organizar servicios por estado
        estados_ordenados = [
            'en_proceso',
            'pausado',
            'reprogramado',
            'no_terminado',
            'no_atendido',
            'cancelado',
            'concluido'
        ]

        # Crear diccionario con conteo por estado
        conteo_estados = {
            estado: servicios.filter(validacion=estado).count()
            for estado in estados_ordenados
        }

        # Obtener servicios por estado
        servicios_por_estado = {
            estado: servicios.filter(validacion=estado)
            for estado in estados_ordenados
        }

        # Calcular porcentaje de completados
        total_servicios = servicios.count()
        porcentaje_concluido = round(
            (conteo_estados['concluido'] / total_servicios * 100)
            if total_servicios > 0 else 0
        )
        context = {
            'titulo': 'Tablero Kanban',
            'estados': Servicio.ESTADOS,
            'servicios_por_estado': servicios_por_estado,
            'estados_ordenados': estados_ordenados,
            'conteo_estados': conteo_estados,
            'total_servicios': total_servicios,
            'porcentaje_concluido': porcentaje_concluido,
            'mes_actual': hoy.strftime("%B %Y"),  # Nombre del mes y año
        }
        return render(request, 'servicios/index.html', context)

@login_required
@require_http_methods(["POST"])
def actualizar_estado_servicio(request):
    servicio_id = request.POST.get('servicio_id')
    nuevo_estado = request.POST.get('nuevo_estado')
    fecha_reprogramacion = request.POST.get('fecha_reprogramacion', None)

    try:
        servicio = Servicio.objects.get(id=servicio_id, tecnico__user=request.user)
        servicio.validacion = nuevo_estado

        if nuevo_estado == 'reprogramado' and fecha_reprogramacion:
            from django.utils.dateparse import parse_date
            # Convertir string a objeto date
            fecha_obj = parse_date(fecha_reprogramacion)
            servicio.fecha_reprogramacion = fecha_obj

        servicio.save()

        # Preparar respuesta
        response_data = {
            'success': True,
            'nuevo_estado': servicio.estado_display,
        }

        # Solo incluir fecha_reprogramacion si existe
        if servicio.fecha_reprogramacion:
            response_data['fecha_reprogramacion'] = servicio.fecha_reprogramacion.isoformat()

        return JsonResponse(response_data)

    except Servicio.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Servicio no encontrado'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)