import json

from django import template
from django.core.serializers.json import DjangoJSONEncoder

from apps.ingredients.models import Ingredient

register = template.Library()


@register.simple_tag
def ingredients_json():
    data = list(Ingredient.objects.values('id', 'name', 'unit').order_by('name'))
    return json.dumps(data, cls=DjangoJSONEncoder)
