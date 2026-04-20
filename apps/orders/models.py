from django.db import models


class Order(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        PANTRY_CHECK = 'pantry_check', 'Pantry Check'
        FINALISED = 'finalised', 'Finalised'

    label = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    requisitions = models.ManyToManyField('requisitions.Requisition', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.label


class OrderRecipe(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='order_recipes')
    recipe = models.ForeignKey('recipes.Recipe', on_delete=models.PROTECT)
    site = models.ForeignKey('sites.Site', on_delete=models.PROTECT)

    def __str__(self):
        return f'{self.recipe.name} @ {self.site.name}'


class OrderLine(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='lines')
    ingredient = models.ForeignKey('ingredients.Ingredient', on_delete=models.PROTECT)
    total_quantity = models.DecimalField(max_digits=10, decimal_places=3, default=0)
    on_hand_quantity = models.DecimalField(max_digits=10, decimal_places=3, default=0)
    final_quantity = models.DecimalField(max_digits=10, decimal_places=3, null=True, blank=True)

    def __str__(self):
        return f'{self.ingredient.name} — {self.order.label}'


class OrderLineAllocation(models.Model):
    class SourceType(models.TextChoices):
        REQUISITION = 'requisition', 'Requisition'
        RECIPE = 'recipe', 'Recipe'

    order_line = models.ForeignKey(OrderLine, on_delete=models.CASCADE, related_name='allocations')
    quantity = models.DecimalField(max_digits=10, decimal_places=3)
    source_type = models.CharField(max_length=20, choices=SourceType.choices)
    requisition_item = models.ForeignKey(
        'requisitions.RequisitionItem', on_delete=models.SET_NULL, null=True, blank=True
    )
    order_recipe = models.ForeignKey(OrderRecipe, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f'{self.quantity} from {self.source_type}'
