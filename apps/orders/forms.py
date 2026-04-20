from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Submit

from .models import Order, OrderRecipe
from apps.requisitions.models import Requisition


class OrderForm(forms.ModelForm):
    requisitions = forms.ModelMultipleChoiceField(
        queryset=Requisition.objects.filter(status=Requisition.Status.SUBMITTED),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label='Include Requisitions',
    )

    class Meta:
        model = Order
        fields = ['label', 'requisitions']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.add_input(Submit('submit', 'Save', css_class='btn btn-primary'))


class OrderRecipeForm(forms.ModelForm):
    class Meta:
        model = OrderRecipe
        fields = ['recipe', 'site']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_tag = False
