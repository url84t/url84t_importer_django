from django import template

register = template.Library()

@register.filter
def index(sequence, position):
    """Get an item from a sequence by index."""
    try:
        return sequence[position]
    except (IndexError, TypeError):
        return None