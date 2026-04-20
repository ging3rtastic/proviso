from django.http import HttpResponse
from django.template.loader import render_to_string
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, CreateView, UpdateView, DeleteView

from .forms import IngredientForm
from .models import Ingredient


class IngredientListView(ListView):
    model = Ingredient
    template_name = 'ingredients/ingredient_list.html'
    context_object_name = 'ingredients'


class IngredientCreateView(CreateView):
    model = Ingredient
    form_class = IngredientForm
    template_name = 'ingredients/ingredient_form.html'
    success_url = reverse_lazy('ingredients:ingredient-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Add Ingredient'
        return context


class IngredientUpdateView(UpdateView):
    model = Ingredient
    form_class = IngredientForm
    template_name = 'ingredients/ingredient_form.html'
    success_url = reverse_lazy('ingredients:ingredient-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = f'Edit {self.object.name}'
        return context


class IngredientDeleteView(DeleteView):
    model = Ingredient
    template_name = 'ingredients/ingredient_confirm_delete.html'
    success_url = reverse_lazy('ingredients:ingredient-list')


class IngredientSearchView(View):
    def get(self, request):
        q = request.GET.get('q', '').strip()
        component_id = request.GET.get('component_id', '')
        if not q:
            return HttpResponse('')
        ingredients = Ingredient.objects.filter(name__icontains=q)[:12]
        html = render_to_string(
            'ingredients/_search_results.html',
            {'ingredients': ingredients, 'component_id': component_id},
            request=request,
        )
        return HttpResponse(html)
