from django.contrib import admin
from .models import Bill, BillItem, Payment


class BillItemInline(admin.TabularInline):
    model = BillItem
    extra = 0
    readonly_fields = ['total_price']
    fields = ['product', 'quantity', 'unit_type', 'unit_price', 'total_price']


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0
    readonly_fields = ['created_at',]
    fields = ['amount', 'received_by', 'notes', 'created_at']


@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'customer', 'total_amount', 'paid_amount',
        'outstanding_amount', 'status', 'created_by', 'created_at', 'tenant'
    ]
    list_filter = ['status', 'created_at', 'whatsapp_sent', 'tenant']
    search_fields = ['customer__name', 'customer__phone', 'created_by__username']
    readonly_fields = ['created_at', 'outstanding_amount']
    inlines = [BillItemInline, PaymentInline]
    
    fieldsets = (
        ('Bill Information', {
            'fields': ('customer', 'created_by', 'tenant')
        }),
        ('Financial Details', {
            'fields': ('total_amount', 'paid_amount', 'outstanding_amount')
        }),
        ('Status & Communication', {
            'fields': ('status', 'whatsapp_sent', 'notes')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        """Show all bills for superusers, tenant-scoped for others"""
        qs = super().get_queryset(request)
        if not request.user.is_superuser:
            return qs.filter(tenant=request.user.tenant)
        return qs


@admin.register(BillItem)
class BillItemAdmin(admin.ModelAdmin):
    list_display = ['bill', 'product', 'quantity', 'unit_type', 'unit_price', 'total_price']
    list_filter = ['unit_type',]
    search_fields = ['bill__id', 'product__name']
    readonly_fields = ['total_price',]
    
    def get_queryset(self, request):
        """Show bill items for bills in user's tenant"""
        qs = super().get_queryset(request)
        if not request.user.is_superuser:
            return qs.filter(bill__tenant=request.user.tenant)
        return qs


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = [
        'customer', 'bill', 'amount', 'received_by',
        'created_at', 'tenant'
    ]
    list_filter = ['created_at', 'tenant']
    search_fields = ['customer__name', 'customer__phone', 'received_by__username']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Payment Details', {
            'fields': ('customer', 'bill', 'amount', 'tenant')
        }),
        ('Processing', {
            'fields': ('received_by', 'notes')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        """Show all payments for superusers, tenant-scoped for others"""
        qs = super().get_queryset(request)
        if not request.user.is_superuser:
            return qs.filter(tenant=request.user.tenant)
        return qs
