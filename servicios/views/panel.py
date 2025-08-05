# servicios/views.py
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views import View
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.db.models import Count
from django.db.models.functions import TruncMonth
from servicios.models import Servicio
from babel.dates import format_date
from datetime import datetime

@method_decorator(login_required, name='dispatch')
class ServicioCountView(View):
    def get(self, request):
        estados = ['pausado', 'concluido', 'en_proceso', 'cancelado', 'reprogramado', 'no_terminado', 'no_atendido']
        servicios_por_estado = {
            f"total_{estado}": Servicio.objects.filter(tecnico__user=request.user, validacion=estado).count()
            for estado in estados
        }

        # Datos para el gráfico de pastel
        estados_labels = [dict(Servicio.ESTADOS).get(estado) for estado in estados]
        estados_data = [servicios_por_estado[f"total_{estado}"] for estado in estados]
        colores = ['#4e73df', '#1cc88a', '#36b9cc', '#e74a3b', '#9b59b6', '#34495e', '#95a5a6']

        # Datos para el gráfico de área (servicios concluidos por mes)
        servicios_mensuales = Servicio.objects.filter(
            tecnico__user=request.user,
            validacion='concluido'
        ).annotate(
            month=TruncMonth('fecha_terminacion')
        ).values('month').annotate(
            total=Count('id')
        ).order_by('month')

        meses = [format_date(s['month'], format="MMMM yyyy", locale="es") for s in servicios_mensuales]
        concluidos_por_mes = [s['total'] for s in servicios_mensuales]
        primer_mes = meses[0] if meses else None
        ultimo_mes = meses[-1] if meses else None
        mes_actual = datetime.now().month
        servicios_mes_actual = Servicio.objects.filter(
            tecnico__user=request.user,
            validacion='en_proceso'
        ).order_by('-fecha_terminacion')[:5]  # Obtén los últimos 5 servicios

        context = {
            'titulo': 'Panel',
            'estados': Servicio.ESTADOS,
            'servicos_total': Servicio.objects.filter(tecnico__user=request.user).count(),
            'total_pausado': servicios_por_estado['total_pausado'],
            'total_concluido': servicios_por_estado['total_concluido'],
            'total_en_proceso': servicios_por_estado['total_en_proceso'],
            'total_cancelado': servicios_por_estado['total_cancelado'],
            'total_reprogramado': servicios_por_estado['total_reprogramado'],
            'total_no_terminado': servicios_por_estado['total_no_terminado'],
            'total_no_atendido': servicios_por_estado['total_no_atendido'],
            'porcentaje_concluido': round((servicios_por_estado['total_concluido'] / Servicio.objects.filter(
                tecnico__user=request.user).count() * 100), 0) if Servicio.objects.filter(
                tecnico__user=request.user).count() > 0 else 0,

            # Datos para gráficos
            'estados_labels': estados_labels,
            'estados_data': estados_data,
            'colores': colores,
            'meses': meses,
            'concluidos_por_mes': concluidos_por_mes,
            'zip_estados_colores': zip(estados_labels, colores),
            'primer_mes': primer_mes,
            'ultimo_mes': ultimo_mes,
            'servicios_mes_actual': servicios_mes_actual,
        }
        return render(request, 'servicios/panel.html', context)