from django.contrib import admin
from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'phone', 'area', 'credit_limit',
        'outstanding_balance', 'available_credit', 'is_active', 'tenant'
    ]
    list_filter = ['is_active', 'area', 'tenant']
    search_fields = ['name', 'phone', 'area']
    readonly_fields = ['created_at', 'available_credit']
    
    fieldsets = (
        ('Customer Information', {
            'fields': ('name', 'phone', 'area', 'tenant')
        }),
        ('Credit Management', {
            'fields': ('credit_limit', 'outstanding_balance', 'available_credit')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        """Show all customers for superusers, tenant-scoped for others"""
        qs = super().get_queryset(request)
        if not request.user.is_superuser:
            return qs.filter(tenant=request.user.tenant)
        return qs
