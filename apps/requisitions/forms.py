from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Submit

from apps.recipes.models import Recipe
from apps.sites.models import Site
from .models import Requisition, RequisitionItem


class RequisitionForm(forms.ModelForm):
    class Meta:
        model = Requisition
        fields = ['site', 'label']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.add_input(Submit('submit', 'Save', css_class='btn btn-primary'))


class RequisitionFromRecipeForm(forms.Form):
    site = forms.ModelChoiceField(queryset=Site.objects.all())
    recipe = forms.ModelChoiceField(queryset=Recipe.objects.all())
    label = forms.CharField(max_length=200, required=False, help_text='Leave blank to auto-generate from recipe name.')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.add_input(Submit('submit', 'Create Requisition', css_class='btn btn-primary'))


class RequisitionItemForm(forms.ModelForm):
    class Meta:
        model = RequisitionItem
        fields = ['ingredient', 'quantity']
        widgets = {
            'ingredient': forms.Select(attrs={'class': 'select select-bordered select-sm w-full'}),
            'quantity': forms.NumberInput(attrs={
                'step': '0.001', 'min': '0',
                'class': 'input input-bordered input-sm w-28',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_tag = False