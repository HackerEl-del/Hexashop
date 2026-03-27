from ..models import Like
from django import template

register = template.Library()

@register.simple_tag()
def get_likes(user):
    products = Like.objects.filter(user=user)
    likes = [item.product for item in products]
    return likes