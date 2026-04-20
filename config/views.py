from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.template.loader import render_to_string
from django.views import View
from django.views.generic import TemplateView

from apps.sites.models import Site
from apps.requisitions.forms import RequisitionItemForm
from apps.requisitions.models import Requisition


class DashboardView(TemplateView):
    template_name = 'dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        sites = Site.objects.all()
        context['sites'] = sites
        site_pk = self.request.GET.get('site')
        active = sites.filter(pk=site_pk).first() if site_pk else sites.first()
        context['active_site'] = active
        context['requisitions'] = (
            Requisition.objects.filter(site=active).select_related('site')
            if active else Requisition.objects.none()
        )
        return context


class DashboardSiteRequisitionsView(View):
    def get(self, request, pk):
        site = get_object_or_404(Site, pk=pk)
        requisitions = Requisition.objects.filter(site=site).select_related('site')
        html = render_to_string(
            'dashboard/_site_requisitions_partial.html',
            {'active_site': site, 'requisitions': requisitions},
            request=request,
        )
        return HttpResponse(html)


class DashboardRequisitionItemsView(View):
    def get(self, request, pk):
        requisition = get_object_or_404(Requisition, pk=pk)
        items = requisition.items.select_related('ingredient')
        html = render_to_string(
            'dashboard/_requisition_items_partial.html',
            {'requisition': requisition, 'items': items, 'item_form': RequisitionItemForm()},
            request=request,
        )
        return HttpResponse(html)