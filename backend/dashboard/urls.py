from django.urls import path

from .views import super_admin_dashboard, tenant_admin_dashboard

app_name = 'dashboard'

urlpatterns = [
    path('super-admin/', super_admin_dashboard, name='super_admin_dashboard'),
    path('tenant-admin/', tenant_admin_dashboard, name='tenant_admin_dashboard'),
]
