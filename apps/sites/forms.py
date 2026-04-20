from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Submit

from .models import Site


class SiteForm(forms.ModelForm):
    class Meta:
        model = Site
        fields = ['name', 'site_type', 'allows_requisitions', 'allows_meals', 'notes']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.add_input(Submit('submit', 'Save', css_class='btn btn-primary'))
