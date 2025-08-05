from django.contrib import admin
from .models import ListaClientesEmpresa,Actividades, Equipo, Servicio, Tecnico


admin.site.register(ListaClientesEmpresa)
admin.site.register(Actividades)
admin.site.register(Equipo)
admin.site.register(Tecnico)


@admin.register(Servicio)
class ServicioAdmin(admin.ModelAdmin):
    list_display = ('id', 'equipo','folio', 'cliente','tecnico',"actividad",'fecha_solicitud', 'fecha_programada', 'fecha_terminacion','fecha_reprogramacion', 'validacion')
    search_fields = ('equipo__nombre', 'cliente__empresa')
    list_filter = ('validacion','tecnico')

    list_editable = ('validacion','tecnico', 'fecha_programada', 'fecha_terminacion', 'fecha_reprogramacion')
