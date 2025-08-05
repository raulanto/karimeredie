from django import template

register = template.Library()

COLORES_ESTADO = {
    'en_proceso': '#3498db',
    'pausado': '#f39c12',
    'concluido': '#2ecc71',
    'cancelado': '#e74c3c',
    'reprogramado': '#9b59b6',
    'no_terminado': '#34495e',
    'no_atendido': '#95a5a6'
}

CLASES_ESTADO = {
    'en_proceso': 'primary',
    'pausado': 'secondary',
    'concluido': 'success',
    'cancelado': 'error',
    'reprogramado': 'info',
    'no_terminado': 'accent',
    'no_atendido': 'secondary'
}

@register.filter(name='estado_color')
def estado_color(estado):
    return COLORES_ESTADO.get(estado, '#999999')

@register.filter(name='estado_clase')
def estado_clase(estado):

    return CLASES_ESTADO.get(estado)


