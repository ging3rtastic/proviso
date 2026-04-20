from django.urls import path

from . import views

app_name = 'orders'

urlpatterns = [
    path('', views.OrderListView.as_view(), name='order-list'),
    path('master-list/', views.MasterListView.as_view(), name='master-list'),
    path('master-list/print/', views.MasterListPrintView.as_view(), name='master-list-print'),
    path('create/', views.OrderCreateView.as_view(), name='order-create'),
    path('<int:pk>/', views.OrderDetailView.as_view(), name='order-detail'),
    path('<int:pk>/delete/', views.OrderDeleteView.as_view(), name='order-delete'),
    path('<int:pk>/recipes/add/', views.OrderRecipeAddView.as_view(), name='recipe-add'),
    path('<int:pk>/recipes/<int:or_pk>/delete/', views.OrderRecipeDeleteView.as_view(), name='recipe-delete'),
]
