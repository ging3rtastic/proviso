"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from config.views import DashboardView, DashboardSiteRequisitionsView, DashboardRequisitionItemsView


urlpatterns = [
    path('', DashboardView.as_view(), name='dashboard'),
    path('dashboard/site/<int:pk>/', DashboardSiteRequisitionsView.as_view(), name='dashboard-site'),
    path('dashboard/requisition/<int:pk>/items/', DashboardRequisitionItemsView.as_view(), name='dashboard-requisition-items'),
    path('admin/', admin.site.urls),
    # App URLs — uncomment as each app is built out
    path('sites/', include('apps.sites.urls')),
    path('ingredients/', include('apps.ingredients.urls')),
    path('recipes/', include('apps.recipes.urls')),
    path('requisitions/', include('apps.requisitions.urls')),
    path('orders/', include('apps.orders.urls')),
]
