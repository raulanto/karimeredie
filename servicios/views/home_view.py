from django.shortcuts import render
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin

class Home(View):
    def get(self, request):
        data = {
            'titulo': 'Bienvenido al Sistema',
            'mensaje': 'Esta es la página de inicio del sistema.'
        }
        return render(request, 'index.html', context=data)


