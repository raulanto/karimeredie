from django.shortcuts import render
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin




class Base(LoginRequiredMixin,View):
    template_name = 'sistema.html'

    def get(self, request):

        data = {
            'titulo': 'Selección de Campos por Cuenca',
        }
        return render(request, self.template_name, context=data)



