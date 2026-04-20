from django.urls import path

from . import views

app_name = 'recipes'

urlpatterns = [
    path('', views.RecipeListView.as_view(), name='recipe-list'),
    path('create/', views.RecipeCreateView.as_view(), name='recipe-create'),
    path('<int:pk>/', views.RecipeDetailView.as_view(), name='recipe-detail'),
    path('<int:pk>/edit/', views.RecipeUpdateView.as_view(), name='recipe-update'),
    path('<int:pk>/delete/', views.RecipeDeleteView.as_view(), name='recipe-delete'),
    path('<int:pk>/ingredients/add/', views.RecipeIngredientAddView.as_view(), name='ingredient-add'),
    path('<int:pk>/ingredients/<int:ri_pk>/delete/', views.RecipeIngredientDeleteView.as_view(), name='ingredient-delete'),
]
