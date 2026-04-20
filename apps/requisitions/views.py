from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, CreateView, DeleteView, DetailView

from .forms import RequisitionForm, RequisitionFromRecipeForm, RequisitionItemForm
from .models import Requisition, RequisitionItem


class RequisitionListView(ListView):
    model = Requisition
    template_name = 'requisitions/requisition_list.html'
    context_object_name = 'requisitions'


class RequisitionCreateView(CreateView):
    model = Requisition
    form_class = RequisitionForm
    template_name = 'requisitions/requisition_form.html'

    def get_initial(self):
        initial = super().get_initial()
        site_pk = self.request.GET.get('site')
        if site_pk:
            initial['site'] = site_pk
        return initial

    def get_success_url(self):
        site_pk = self.request.POST.get('site')
        if site_pk:
            return f'/?site={site_pk}'
        return reverse_lazy('requisitions:requisition-detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'New Requisition'
        site_pk = self.request.GET.get('site')
        context['back_url'] = f'/?site={site_pk}' if site_pk else reverse_lazy('requisitions:requisition-list')
        return context


class RequisitionFromRecipeCreateView(View):
    template_name = 'requisitions/requisition_from_recipe_form.html'

    def _context(self, form, site_pk=None):
        return {
            'form': form,
            'page_title': 'New Requisition from Recipe',
            'back_url': f'/?site={site_pk}' if site_pk else '/',
        }

    def get(self, request):
        site_pk = request.GET.get('site')
        form = RequisitionFromRecipeForm(initial={'site': site_pk} if site_pk else {})
        return render(request, self.template_name, self._context(form, site_pk))

    def post(self, request):
        form = RequisitionFromRecipeForm(request.POST)
        if form.is_valid():
            site = form.cleaned_data['site']
            recipe = form.cleaned_data['recipe']
            label = form.cleaned_data.get('label') or f'Recipe: {recipe.name}'
            requisition = Requisition.objects.create(
                site=site,
                label=label,
                source_recipe=recipe,
            )
            for ri in recipe.recipe_ingredients.select_related('ingredient'):
                RequisitionItem.objects.create(
                    requisition=requisition,
                    ingredient=ri.ingredient,
                    quantity=ri.quantity,
                )
            return redirect(f'/?site={site.pk}')
        site_pk = request.POST.get('site')
        return render(request, self.template_name, self._context(form, site_pk))


class RequisitionDetailView(DetailView):
    model = Requisition
    template_name = 'requisitions/requisition_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['item_form'] = RequisitionItemForm()
        return context


class RequisitionDeleteView(DeleteView):
    model = Requisition
    template_name = 'requisitions/requisition_confirm_delete.html'
    success_url = reverse_lazy('requisitions:requisition-list')


class RequisitionSubmitView(View):
    def post(self, request, pk):
        requisition = get_object_or_404(Requisition, pk=pk)
        if requisition.status == Requisition.Status.DRAFT:
            requisition.status = Requisition.Status.SUBMITTED
            requisition.save()
        return redirect('requisitions:requisition-detail', pk=pk)


class RequisitionItemAddView(View):
    def post(self, request, pk):
        from django.template.loader import render_to_string
        requisition = get_object_or_404(Requisition, pk=pk)
        form = RequisitionItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.requisition = requisition
            item.save()
            # Dashboard expand panel re-renders the full section for a fresh form.
            # Detail page appends just the row.
            hx_target = request.META.get('HTTP_HX_TARGET', '')
            if hx_target.startswith('expand-items-'):
                items = requisition.items.select_related('ingredient')
                html = render_to_string(
                    'dashboard/_requisition_items_partial.html',
                    {'requisition': requisition, 'items': items, 'item_form': RequisitionItemForm()},
                    request=request,
                )
                return HttpResponse(html)
            return render_item_row(item)
        return HttpResponse(
            f'<tr><td colspan="3" class="text-error text-sm">{form.errors.as_text()}</td></tr>',
            status=422,
        )


class RequisitionItemDeleteView(View):
    def post(self, request, pk, item_pk):
        item = get_object_or_404(RequisitionItem, pk=item_pk, requisition_id=pk)
        item.delete()
        return HttpResponse('')


def render_item_row(item):
    from django.template.loader import render_to_string
    html = render_to_string('requisitions/_item_row_partial.html', {'item': item})
    return HttpResponse(html)