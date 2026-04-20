from django.urls import path

from . import views

app_name = 'ingredients'

urlpatterns = [
    path('', views.IngredientListView.as_view(), name='ingredient-list'),
    path('search/', views.IngredientSearchView.as_view(), name='search'),
    path('create/', views.IngredientCreateView.as_view(), name='ingredient-create'),
    path('<int:pk>/edit/', views.IngredientUpdateView.as_view(), name='ingredient-update'),
    path('<int:pk>/delete/', views.IngredientDeleteView.as_view(), name='ingredient-delete'),
]
