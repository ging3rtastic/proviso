from django.db import models


class Requisition(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        SUBMITTED = 'submitted', 'Submitted'

    site = models.ForeignKey('sites.Site', on_delete=models.PROTECT)
    label = models.CharField(max_length=200, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    source_recipe = models.ForeignKey(
        'recipes.Recipe',
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='requisitions',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.label or f'Requisition #{self.pk}'


class RequisitionItem(models.Model):
    requisition = models.ForeignKey(Requisition, on_delete=models.CASCADE, related_name='items')
    ingredient = models.ForeignKey('ingredients.Ingredient', on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=10, decimal_places=3)

    def __str__(self):
        return f'{self.ingredient.name} × {self.quantity}'
