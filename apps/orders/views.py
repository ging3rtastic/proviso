from collections import defaultdict, OrderedDict

from django.db.models import Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import ListView, CreateView, DeleteView, DetailView, TemplateView

from apps.ingredients.models import Ingredient
from apps.requisitions.models import Requisition, RequisitionItem
from .forms import OrderForm, OrderRecipeForm
from .models import Order, OrderRecipe


class OrderListView(ListView):
    model = Order
    template_name = 'orders/order_list.html'
    context_object_name = 'orders'


class OrderCreateView(CreateView):
    model = Order
    form_class = OrderForm
    template_name = 'orders/order_form.html'

    def get_success_url(self):
        return reverse_lazy('orders:order-detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'New Order'
        return context


class OrderDetailView(DetailView):
    model = Order
    template_name = 'orders/order_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['recipe_form'] = OrderRecipeForm()
        return context


class OrderDeleteView(DeleteView):
    model = Order
    template_name = 'orders/order_confirm_delete.html'
    success_url = reverse_lazy('orders:order-list')


class OrderRecipeAddView(View):
    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        form = OrderRecipeForm(request.POST)
        if form.is_valid():
            or_ = form.save(commit=False)
            or_.order = order
            or_.save()
            return render_order_recipe_row(or_)
        return HttpResponse(
            f'<tr><td colspan="3" class="text-error text-sm">{form.errors.as_text()}</td></tr>',
            status=422,
        )


class OrderRecipeDeleteView(View):
    def post(self, request, pk, or_pk):
        or_ = get_object_or_404(OrderRecipe, pk=or_pk, order_id=pk)
        or_.delete()
        return HttpResponse('')


class MasterListView(TemplateView):
    template_name = 'orders/master_list.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        rows = (
            RequisitionItem.objects
            .values(
                'ingredient__name', 'ingredient__unit', 'ingredient__category',
                'requisition__pk', 'requisition__label',
                'requisition__status', 'requisition__site__name',
            )
            .annotate(subtotal=Sum('quantity'))
            .order_by(
                'ingredient__category', 'ingredient__name',
                'requisition__site__name', 'requisition__pk',
            )
        )

        category_labels = dict(Ingredient.Category.choices)
        categories = {}  # cat_key -> { label, ingredients: { name -> {...} } }

        for row in rows:
            cat_key = row['ingredient__category'] or 'other'
            name    = row['ingredient__name']

            if cat_key not in categories:
                categories[cat_key] = {
                    'label': category_labels.get(cat_key, cat_key.title()),
                    'ingredients': {},
                }

            ings = categories[cat_key]['ingredients']
            if name not in ings:
                ings[name] = {
                    'name': name,
                    'unit': row['ingredient__unit'],
                    'total': 0,
                    'sites': {},
                    'sources': [],
                }

            ings[name]['total'] += row['subtotal']

            site = row['requisition__site__name']
            ings[name]['sites'][site] = ings[name]['sites'].get(site, 0) + row['subtotal']

            req_pk = row['requisition__pk']
            ings[name]['sources'].append({
                'site': site,
                'label': row['requisition__label'] or f'Requisition #{req_pk}',
                'pk': req_pk,
                'subtotal': row['subtotal'],
                'is_draft': row['requisition__status'] == Requisition.Status.DRAFT,
            })

        # Flatten to lists for template
        categories_list = []
        for cat in categories.values():
            ing_list = []
            for ing in cat['ingredients'].values():
                ing['sites_list'] = [
                    {'name': s, 'qty': q, 'unit': ing['unit']}
                    for s, q in ing['sites'].items()
                ]
                ing_list.append(ing)
            categories_list.append({'label': cat['label'], 'ingredients': ing_list})

        context['categories'] = categories_list
        context['draft_requisitions'] = (
            Requisition.objects
            .filter(status=Requisition.Status.DRAFT)
            .select_related('site')
            .order_by('site__name', 'created_at')
        )
        return context


class MasterListPrintView(TemplateView):
    template_name = 'orders/master_list_print.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        items = (
            RequisitionItem.objects
            .select_related('ingredient', 'requisition', 'requisition__site')
            .order_by(
                'ingredient__category', 'ingredient__name',
                'requisition__site__name', 'requisition__pk',
            )
        )

        category_labels = dict(Ingredient.Category.choices)
        categories = OrderedDict()
        sites = OrderedDict()

        for item in items:
            ing_name  = item.ingredient.name
            cat_key   = item.ingredient.category or 'other'
            site_name = item.requisition.site.name
            req       = item.requisition

            # Category → ingredient aggregation
            if cat_key not in categories:
                categories[cat_key] = {
                    'label': category_labels.get(cat_key, cat_key.title()),
                    'ingredients': OrderedDict(),
                }
            ings = categories[cat_key]['ingredients']
            if ing_name not in ings:
                ings[ing_name] = {
                    'name': ing_name,
                    'unit': item.ingredient.unit,
                    'total': 0,
                    'sites': OrderedDict(),
                }
            ings[ing_name]['total'] += item.quantity
            ings[ing_name]['sites'][site_name] = (
                ings[ing_name]['sites'].get(site_name, 0) + item.quantity
            )

            # Per-site breakdown
            if site_name not in sites:
                sites[site_name] = {'name': site_name, 'requisitions': OrderedDict()}
            if req.pk not in sites[site_name]['requisitions']:
                sites[site_name]['requisitions'][req.pk] = {
                    'label': str(req), 'status': req.status, 'items': [],
                }
            sites[site_name]['requisitions'][req.pk]['items'].append({
                'name': ing_name,
                'unit': item.ingredient.unit,
                'quantity': item.quantity,
            })

        # Flatten for templates
        categories_list = [
            {'label': c['label'], 'ingredients': list(c['ingredients'].values())}
            for c in categories.values()
        ]
        sites_list = [
            {'name': s['name'], 'requisitions': list(s['requisitions'].values())}
            for s in sites.values()
        ]

        context['categories'] = categories_list
        context['sites'] = sites_list
        context['generated_at'] = timezone.now()
        context['draft_count'] = Requisition.objects.filter(status=Requisition.Status.DRAFT).count()
        return context


def render_order_recipe_row(or_):
    from django.template.loader import render_to_string
    html = render_to_string('orders/_order_recipe_row_partial.html', {'or_': or_})
    return HttpResponse(html)
