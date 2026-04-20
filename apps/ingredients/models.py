from django.db import models


class Ingredient(models.Model):
    class Unit(models.TextChoices):
        KG = 'kg', 'kg'
        G = 'g', 'g'
        L = 'l', 'l'
        ML = 'ml', 'ml'
        CUP = 'cup', 'cup'
        UNIT = 'unit', 'unit'
        BAG = 'bag', 'bag'
        TSP = 'tsp', 'tsp'
        TBSP = 'tbsp', 'tbsp'
        HEAD = 'head', 'head'
        TIN = 'tin', 'tin'
        LOAF = 'loaf', 'loaf'
        JAR = 'jar', 'jar'
        PACK = 'pack', 'pack'
        BOTTLE = 'bottle', 'bottle'
        POD = 'pod', 'pod'

    class Category(models.TextChoices):
        GRAINS   = 'grains',    'Flours & Grains'
        RICE     = 'rice',      'Rice & Pasta'
        SUGARS   = 'sugars',    'Sugars & Sweeteners'
        BAKING   = 'baking',    'Leavening & Baking'
        FATS     = 'fats',      'Fats & Oils'
        DAIRY    = 'dairy',     'Dairy'
        EGGS     = 'eggs',      'Eggs'
        PROTEINS = 'proteins',  'Proteins'
        VEG      = 'veg',       'Vegetables'
        FRUITS   = 'fruits',    'Fruits'
        NUTS     = 'nuts',      'Nuts & Seeds'
        SAUCES   = 'sauces',    'Sauces & Condiments'
        SPICES   = 'spices',    'Spices & Herbs'
        OTHER    = 'other',     'Other'

    name     = models.CharField(max_length=200, unique=True)
    unit     = models.CharField(max_length=10, choices=Unit.choices)
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.OTHER)
    notes    = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['category', 'name']

    def __str__(self):
        return self.name
