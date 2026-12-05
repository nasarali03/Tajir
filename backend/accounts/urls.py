from django.urls import path, include
from rest_framework_simplejwt.views import TokenRefreshView
from dashboard.views import super_admin_dashboard

from accounts.api.views import LoginView
from accounts.api.views import LogoutView
from accounts.api.views import SignupView
from accounts.api.views import ProfileView
from accounts.api.views import ForgotPasswordView, ResetPasswordView
from accounts.api.views import get_worker_permissions, update_worker_permissions
from accounts.api.views import (
    create_tenant,
    list_tenants,
    get_tenant_detail,
    update_tenant,
    deactivate_tenant,
    update_tenant_permissions,
    list_permissions,
    update_tenant_admin_email)

from accounts.api.views import (
    create_user,
    list_users,
    update_user,
    delete_user)

app_name = 'accounts'

urlpatterns = [
    # Authentication endpoints
    path('signup/', SignupView.as_view(), name='signup'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('profile/', ProfileView.as_view(), name='get_profile'),
    path('forgot-password/', ForgotPasswordView.as_view(), name='forgot_password'),
    path('reset-password/', ResetPasswordView.as_view(), name='reset_password'),
    
    # Tenant management endpoints (Super Admin only)
    path('permissions/', list_permissions, name='list_permissions'),
    path('tenants/create/', create_tenant, name='create_tenant'),
    path('tenants/', list_tenants, name='list_tenants'),
    path('tenants/<int:tenant_id>/', get_tenant_detail, name='get_tenant_detail'),
    path('tenants/<int:tenant_id>/update/', update_tenant, name='update_tenant'),
    path('tenants/<int:tenant_id>/admin-email/update/', update_tenant_admin_email, name='update_tenant_admin_email'),
    path('tenants/<int:tenant_id>/deactivate/', deactivate_tenant, name='deactivate_tenant'),
    path('tenants/<int:tenant_id>/permissions/update/', update_tenant_permissions, name='update_tenant_permissions'),
    path('tenants/dashboard/', super_admin_dashboard, name='super_admin_dashboard_legacy'),
    path('dashboard/', include('dashboard.urls')),
    
    # Worker permission endpoints (Tenant Admin only)
    path('users/<int:user_id>/permissions/', get_worker_permissions, name='get_worker_permissions'),
    path('users/<int:user_id>/permissions/update/', update_worker_permissions, name='update_worker_permissions'),
    
    # User management endpoints (Tenant Admin only)
    path('users/create/', create_user, name='create_user'),
    path('users/', list_users, name='list_users'),
    path('users/<int:user_id>/update/', update_user, name='update_user'),
    path('users/<int:user_id>/delete/', delete_user, name='delete_user'),
]
