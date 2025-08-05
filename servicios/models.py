from django.db import models
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.validators import FileExtensionValidator

class Tecnico(models.Model):
    nombre = models.CharField(max_length=100, blank=True)
    telefono = models.CharField(max_length=15, blank=True)
    avatar = models.ImageField(default='default.jpg', upload_to='profile_images')
    user = models.OneToOneField(User, on_delete=models.CASCADE, blank=True, null=True)
    def __str__(self):
        return self.nombre




class ListaClientesEmpresa(models.Model):
    encargado_nombre = models.CharField(max_length=100, blank=True)
    direccion_empresa = models.CharField(max_length=255,blank=True)
    encargado_telefono= models.CharField(max_length=15,blank=True)
    empresa_telefono= models.CharField(max_length=15,blank=True)
    empresa = models.CharField(max_length=100,blank=True)
    email = models.EmailField(blank=True)
    siteEmpresa = models.CharField(max_length=35,blank=True)

    def __str__(self):
        return self.empresa


class Actividades(models.Model):
    actividad = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.actividad

    class Meta:
        verbose_name_plural = "Actividades"


class Equipo(models.Model):
    nombre = models.CharField(max_length=100, blank=True)
    marca = models.CharField(max_length=100, blank=True)
    modelo = models.CharField(max_length=100, blank=True)
    serie = models.CharField(max_length=100, blank=True)
    cliente = models.ForeignKey(ListaClientesEmpresa, on_delete=models.CASCADE,blank=True)
    referencias = models.TextField(blank=True)

    def __str__(self):
        return self.nombre


class Servicio(models.Model):
    ESTADOS = (
        ('pausado', 'Pausado'),
        ('concluido', 'Concluido'),
        ('en_proceso', 'En Proceso'),
        ('cancelado', 'Cancelado'),
        ('reprogramado', 'Reprogramado'),
        ('no_terminado', 'No Terminado'),
        ('no_atendido', 'No Atendido'),
    )

    folio = models.CharField(max_length=100, blank=True)
    equipo = models.ForeignKey(Equipo, on_delete=models.CASCADE,blank=True)
    cliente = models.ForeignKey(ListaClientesEmpresa, on_delete=models.CASCADE,blank=True)
    requerimientos_especiales = models.CharField(max_length=100, blank=True)
    refacciones = models.CharField(max_length=100, blank=True)
    tecnico = models.ForeignKey(Tecnico, on_delete=models.CASCADE, blank=True, null=True)
    actividad= models.ForeignKey(Actividades, on_delete=models.CASCADE, blank=True, null=True)

    fecha_solicitud = models.DateField(auto_now_add=True)
    fecha_programada = models.DateField(blank=True)
    fecha_terminacion = models.DateField(blank=True,null=True)
    fecha_actulizacion = models.DateField(auto_now=True)
    fecha_reprogramacion = models.DateField(blank=True, null=True)



    validacion = models.CharField(
        max_length=100,
        blank=True,
        choices=ESTADOS
    )

    def save(self, *args, **kwargs):
        if self.validacion == 'concluido' and not self.fecha_terminacion:
            self.fecha_terminacion = timezone.now().date()
        elif self.validacion == 'reprogramado' and not self.fecha_reprogramacion:
            self.fecha_reprogramacion = timezone.now().date()
        super().save(*args, **kwargs)

    @property
    def estado_display(self):
        return dict(self.ESTADOS).get(self.validacion, self.validacion)

    def __str__(self):
        return f"{self.folio} - {self.cliente.empresa}"

class DocumentoServicio(models.Model):
    servicio = models.ForeignKey(Servicio, on_delete=models.CASCADE, related_name='documentos')
    archivo = models.FileField(upload_to='documentos_servicios/', validators=[FileExtensionValidator(['pdf'])])
    nombre = models.CharField(max_length=255)
    fecha_carga = models.DateTimeField(auto_now_add=True)
    descripcion = models.TextField(blank=True)

    def __str__(self):
        return f"{self.nombre} - {self.servicio.folio}"

    def delete(self, *args, **kwargs):
        # Eliminar el archivo físico al borrar el registro
        self.archivo.delete()
        super().delete(*args, **kwargs)

