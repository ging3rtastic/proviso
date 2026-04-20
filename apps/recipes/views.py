from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView

from .forms import RecipeForm, RecipeIngredientForm
from .models import Recipe, RecipeIngredient


class RecipeListView(ListView):
    model = Recipe
    template_name = 'recipes/recipe_list.html'
    context_object_name = 'recipes'


class RecipeCreateView(CreateView):
    model = Recipe
    form_class = RecipeForm
    template_name = 'recipes/recipe_form.html'
    success_url = reverse_lazy('recipes:recipe-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Add Recipe'
        return context


class RecipeDetailView(DetailView):
    model = Recipe
    template_name = 'recipes/recipe_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['ingredient_form'] = RecipeIngredientForm()
        return context


class RecipeUpdateView(UpdateView):
    model = Recipe
    form_class = RecipeForm
    template_name = 'recipes/recipe_form.html'

    def get_success_url(self):
        return reverse_lazy('recipes:recipe-detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = f'Edit {self.object.name}'
        return context


class RecipeDeleteView(DeleteView):
    model = Recipe
    template_name = 'recipes/recipe_confirm_delete.html'
    success_url = reverse_lazy('recipes:recipe-list')


class RecipeIngredientAddView(View):
    def post(self, request, pk):
        recipe = get_object_or_404(Recipe, pk=pk)
        form = RecipeIngredientForm(request.POST)
        if form.is_valid():
            ri = form.save(commit=False)
            ri.recipe = recipe
            ri.save()
            return render_ingredient_row(ri)
        # Return form errors as a simple row with error message
        return HttpResponse(
            f'<tr><td colspan="4" class="text-error text-sm">{form.errors.as_text()}</td></tr>',
            status=422,
        )


class RecipeIngredientDeleteView(View):
    def post(self, request, pk, ri_pk):
        ri = get_object_or_404(RecipeIngredient, pk=ri_pk, recipe_id=pk)
        ri.delete()
        return HttpResponse('')


def render_ingredient_row(ri):
    from django.template.loader import render_to_string
    html = render_to_string('recipes/_ingredient_row_partial.html', {'ri': ri})
    return HttpResponse(html)
