from django.urls import path

from . import views

app_name = 'requisitions'

urlpatterns = [
    path('', views.RequisitionListView.as_view(), name='requisition-list'),
    path('create/', views.RequisitionCreateView.as_view(), name='requisition-create'),
    path('create-from-recipe/', views.RequisitionFromRecipeCreateView.as_view(), name='requisition-create-from-recipe'),
    path('<int:pk>/', views.RequisitionDetailView.as_view(), name='requisition-detail'),
    path('<int:pk>/delete/', views.RequisitionDeleteView.as_view(), name='requisition-delete'),
    path('<int:pk>/submit/', views.RequisitionSubmitView.as_view(), name='requisition-submit'),
    path('<int:pk>/items/add/', views.RequisitionItemAddView.as_view(), name='item-add'),
    path('<int:pk>/items/<int:item_pk>/delete/', views.RequisitionItemDeleteView.as_view(), name='item-delete'),
]
