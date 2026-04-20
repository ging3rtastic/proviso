from django.db import models


class Site(models.Model):
    class SiteType(models.TextChoices):
        HOME = 'home', 'Home'
        PANTRY = 'pantry', 'Pantry'
        BAKERY = 'bakery', 'Bakery'
        OTHER = 'other', 'Other'

    name = models.CharField(max_length=200)
    site_type = models.CharField(max_length=20, choices=SiteType.choices)
    allows_requisitions = models.BooleanField(default=False)
    allows_meals = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name
