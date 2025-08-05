from django.views.generic import DeleteView, ListView, DetailView,CreateView,View
from django.utils.decorators import method_decorator
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from servicios.models import Servicio,DocumentoServicio
from servicios.forms.documento_forms import DocumentoServicioForm
from django.contrib import messages
from django.urls import reverse_lazy
from django.http import JsonResponse
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect
@method_decorator(login_required, name='dispatch')
class ServicioListView(ListView):
    model = Servicio
    template_name = 'servicios/servicio_list.html'
    context_object_name = 'servicios'

    def get_queryset(self):
        return Servicio.objects.filter(tecnico__user=self.request.user).select_related(
            'cliente', 'equipo', 'tecnico'
        )

class ServicioDetailView(DetailView):
    model = Servicio
    template_name = 'servicios/servicio.html'
    context_object_name = 'servicio'

    def get_queryset(self):
        return Servicio.objects.filter(tecnico__user=self.request.user).select_related(
            'cliente', 'equipo', 'tecnico'
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['documentos'] = self.object.documentos.all().order_by('-fecha_carga')
        context['documento_form'] = DocumentoServicioForm()
        return context

class DocumentoServicioCreateView(CreateView):
    model = DocumentoServicio
    form_class = DocumentoServicioForm

    def form_valid(self, form):
        form.instance.servicio_id = self.kwargs['servicio_id']
        self.object = form.save()
        return JsonResponse({
            'success': True,
            'message': 'Documento guardado correctamente'
        })

    def form_invalid(self, form):
        return JsonResponse({
            'success': False,
            'errors': form.errors.get_json_data()
        }, status=400)


    
class DocumentoServicioDeleteView(DeleteView):
    model = DocumentoServicio
    template_name = 'servicios/confirmar_eliminar_documento.html'

    def get_success_url(self):
        messages.success(self.request, 'Documento eliminado correctamente')
        return reverse('servicios:servicio_detail', kwargs={'pk': self.object.servicio.pk})

    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        if self.object.servicio.tecnico.user != request.user:
            messages.error(request, 'No tienes permiso para eliminar este documento')
            return redirect(reverse('servicio_detail', kwargs={'pk': self.object.servicio.pk}))

        # Eliminar el archivo físico
        self.object.archivo.delete()

        # Eliminar el registro de la base de datos
        response = super().delete(request, *args, **kwargs)
        return response



class EliminarDocumentoView(View):
    def post(self, request, pk):
        documento = get_object_or_404(DocumentoServicio, pk=pk)
        if documento.servicio.tecnico.user == request.user:
            documento.archivo.delete()
            documento.delete()
            messages.success(request, 'Documento eliminado correctamente')
        else:
            messages.error(request, 'No tienes permiso para esta acción')
        return HttpResponseRedirect(reverse('servicios:servicio_detail', kwargs={'pk': documento.servicio.pk}))