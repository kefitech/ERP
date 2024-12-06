from django import template

register = template.Library()

@register.filter
def is_numeric(value):
    try:
        float(value)  # Try converting to float
        return True
    except (ValueError, TypeError):
        return False
