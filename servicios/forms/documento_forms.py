from django import forms
from servicios.models import DocumentoServicio

class DocumentoServicioForm(forms.ModelForm):
    class Meta:
        model = DocumentoServicio
        fields = ['nombre', 'archivo', 'descripcion']
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 3}),
        }

    def clean_archivo(self):
        archivo = self.cleaned_data.get('archivo')
        if archivo:
            if not archivo.name.endswith('.pdf'):
                raise forms.ValidationError("Solo se permiten archivos PDF")
            if archivo.size > 10 * 1024 * 1024:  # 10MB
                raise forms.ValidationError("El archivo no puede superar los 10MB")
        return archivo