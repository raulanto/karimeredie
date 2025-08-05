from django import template

register = template.Library()

@register.filter
def dict_key(d, key):
    return dict(d).get(key, key)


