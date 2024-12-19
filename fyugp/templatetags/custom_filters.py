from django import template

register = template.Library()

@register.filter
def is_numeric(value):
    try:
        float(value)  # Try converting to float
        return True
    except (ValueError, TypeError):
        return False

@register.filter
def to_float(value):
    try:
        return float(value)
    except (ValueError, TypeError):
        return None
