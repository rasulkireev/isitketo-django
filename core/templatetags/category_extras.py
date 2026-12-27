from django import template

from core import categories

register = template.Library()


@register.filter
def public_category(category):
    return categories.public_category(category)
