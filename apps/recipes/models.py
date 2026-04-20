from django.db import models


class Recipe(models.Model):
    name = models.CharField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class RecipeIngredient(models.Model):
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='recipe_ingredients')
    ingredient = models.ForeignKey('ingredients.Ingredient', on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=10, decimal_places=3)
    notes = models.CharField(max_length=200, blank=True)

    class Meta:
        unique_together = [('recipe', 'ingredient')]

    def __str__(self):
        return f'{self.ingredient.name} × {self.quantity}'
