from django.contrib import admin
from .models import Product, StockMovement


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'category', 'unit_type', 'sell_price',
        'stock_quantity', 'low_stock_threshold', 'is_active', 'tenant'
    ]
    list_filter = ['unit_type', 'is_active', 'category', 'tenant']
    search_fields = ['name', 'category']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'category', 'tenant')
        }),
        ('Unit Configuration', {
            'fields': ('unit_type', 'units_per_pack', 'packs_per_carton')
        }),
        ('Pricing', {
            'fields': ('buy_price', 'sell_price')
        }),
        ('Stock Management', {
            'fields': ('stock_quantity', 'low_stock_threshold', 'is_active')
        }),
        # ('Timestamps', {
        #     'fields': ('created_at', 'updated_at'),
        #     'classes': ('collapse',)
        # }),
    )
    
    def get_queryset(self, request):
        """Show all products for superusers, tenant-scoped for others"""
        qs = super().get_queryset(request)
        if not request.user.is_superuser:
            return qs.filter(tenant=request.user.tenant)
        return qs


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = [
        'product', 'movement_type', 'quantity', 'performed_by',
        'created_at', 'tenant'
    ]
    list_filter = ['movement_type', 'created_at', 'tenant']
    search_fields = ['product__name', 'performed_by__username', 'notes']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Movement Details', {
            'fields': ('product', 'movement_type', 'quantity', 'tenant')
        }),
        ('References', {
            'fields': ('reference_bill', 'performed_by')
        }),
        ('Additional Info', {
            'fields': ('notes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        """Show all stock movements for superusers, tenant-scoped for others"""
        qs = super().get_queryset(request)
        if not request.user.is_superuser:
            return qs.filter(tenant=request.user.tenant)
        return qs
