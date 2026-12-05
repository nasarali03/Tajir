from django.contrib import admin


class DjangoAdminSite(admin.AdminSite):
    def has_permission(self, request):
        u = request.user
        return u.is_active and u.is_staff and u.role == 'django_admin'
