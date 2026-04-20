from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView

from .forms import SiteForm
from .models import Site


class SiteListView(ListView):
    model = Site
    template_name = 'sites/site_list.html'
    context_object_name = 'sites'


class SiteCreateView(CreateView):
    model = Site
    form_class = SiteForm
    template_name = 'sites/site_form.html'
    success_url = reverse_lazy('sites:site-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Add Site'
        return context


class SiteUpdateView(UpdateView):
    model = Site
    form_class = SiteForm
    template_name = 'sites/site_form.html'
    success_url = reverse_lazy('sites:site-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = f'Edit {self.object.name}'
        return context


class SiteDeleteView(DeleteView):
    model = Site
    template_name = 'sites/site_confirm_delete.html'
    success_url = reverse_lazy('sites:site-list')
