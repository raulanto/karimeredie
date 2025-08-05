from django.urls import path

from servicios.views.base_view import Base
from servicios.views.home_view import Home
from servicios.views.index import KanbanView, actualizar_estado_servicio
from servicios.views.panel import ServicioCountView
from servicios.views.calendario import CalendarView, eventos_calendario
from servicios.views.servicio import ServicioListView, ServicioDetailView, DocumentoServicioCreateView, \
    DocumentoServicioDeleteView, EliminarDocumentoView
from servicios.views.pdf_servicio import generar_pdf_servicio


app_name = 'servicios'

urlpatterns = [
    path('kanba/', KanbanView.as_view(), name='kamba'),
    path('', Home.as_view(), name='index'),  # Home page
    path('base/', Base.as_view(), name='base'),
    path('actualizar-estado/', actualizar_estado_servicio, name='actualizar_estado_servicio'),
    path('panel/', ServicioCountView.as_view(), name='panel'),
    path('calendario/', CalendarView.as_view(), name='calendar_view'),
    path('calendario/eventos/', eventos_calendario, name='eventos_calendario'),
    path('servicios/', ServicioListView.as_view(), name='servicio_list'),
    path('servicios/<int:pk>/', ServicioDetailView.as_view(), name='servicio_detail'),
    path('servicios/<int:servicio_id>/documentos/agregar/',
         DocumentoServicioCreateView.as_view(),
         name='agregar_documento'),
    path('documentos/<int:pk>/eliminar/',
         DocumentoServicioDeleteView.as_view(),
         name='eliminar_documento'),
    # Para el enfoque clásico con confirmación

    # O para el enfoque con POST directo
    path('documentos/<int:pk>/eliminar/',
         EliminarDocumentoView.as_view(),
         name='eliminar_documento'),
    path('servicios/<int:pk>/pdf/', generar_pdf_servicio, name='servicio_pdf'),
]
