from django.urls import path

from . import views

app_name = 'sites'

urlpatterns = [
    path('', views.SiteListView.as_view(), name='site-list'),
    path('create/', views.SiteCreateView.as_view(), name='site-create'),
    path('<int:pk>/edit/', views.SiteUpdateView.as_view(), name='site-update'),
    path('<int:pk>/delete/', views.SiteDeleteView.as_view(), name='site-delete'),
]
