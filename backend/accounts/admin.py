from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from accounts.models.user import User
from accounts.models.tenant import Permission, Tenant, TenantPermission
from accounts.models.worker_permission import WorkerPermission

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'role', 'tenant', 'is_active']
    list_filter = ['role', 'is_active', 'tenant']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Custom Fields', {'fields': ('role', 'tenant', 'is_tenant_admin', 'phone_number', 'profile_picture')}),
    )


@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'category', 'is_active']
    list_filter = ['category', 'is_active']
    search_fields = ['code', 'name']


@admin.register(TenantPermission)
class TenantPermissionAdmin(admin.ModelAdmin):
    list_display = ['tenant', 'permission', 'is_active', 'granted_at', 'expires_at']
    list_filter = ['tenant', 'is_active', 'granted_at']
    search_fields = ['tenant__name', 'permission__code', 'permission__name']
    readonly_fields = ['granted_at']


@admin.register(WorkerPermission)
class WorkerPermissionAdmin(admin.ModelAdmin):
    list_display = ['user', 'tenant', 'can_create_bill', 'can_view_stock', 'can_manage_customers', 'created_at']
    list_filter = ['tenant', 'can_create_bill', 'can_view_stock', 'can_manage_customers', 'created_at']
    search_fields = ['user__username', 'user__email', 'user__first_name', 'user__last_name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('User & Tenant', {
            'fields': ('user', 'tenant')
        }),
        ('Billing Permissions', {
            'fields': ('can_create_bill', 'can_view_all_bills', 'can_request_correction')
        }),
        ('Stock Permissions', {
            'fields': ('can_view_stock', 'can_record_stock_in')
        }),
        ('Customer Permissions', {
            'fields': ('can_manage_customers', 'can_view_balances')
        }),
        ('Report Permissions', {
            'fields': ('can_view_reports',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )