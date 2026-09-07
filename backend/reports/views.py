from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Sum, Count, F
from django.utils import timezone
from datetime import timedelta
from inventory.models import Product
from customers.models import Customer
from billing.models import Bill, Payment
from core.permissions import HasWorkerPermission
from customers.serializers import CustomerSerializer

class ReportsViewSet(viewsets.ViewSet):
    """ViewSet for various business reports"""
    
    permission_classes = [HasWorkerPermission]
    required_permission = 'reports'
    
    @action(detail=False, methods=['get'])
    def dashboard(self, request):
        """Get dashboard summary data"""
        tenant = request.user.tenant
        
        # Product summary
        total_products = Product.objects.filter(tenant=tenant).count()
        low_stock_products = Product.objects.filter(
            tenant=tenant, 
            current_stock__lte=F('min_stock_level')
        ).count()
        
        # Customer summary
        total_customers = Customer.objects.filter(tenant=tenant).count()
        active_customers = Customer.objects.filter(
            tenant=tenant, 
            is_active=True
        ).count()
        
        # Billing summary
        total_bills = Bill.objects.filter(tenant=tenant).count()
        total_sales = Bill.objects.filter(tenant=tenant).aggregate(
            total=Sum('total_amount')
        )['total'] or 0
        
        total_payments = Payment.objects.filter(
            bill__tenant=tenant
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        outstanding_amount = total_sales - total_payments
        
        return Response({
            'products': {
                'total': total_products,
                'low_stock': low_stock_products
            },
            'customers': {
                'total': total_customers,
                'active': active_customers
            },
            'billing': {
                'total_bills': total_bills,
                'total_sales': total_sales,
                'total_payments': total_payments,
                'outstanding_amount': outstanding_amount
            }
        })
    
    @action(detail=False, methods=['get'], url_path='daily')
    def daily_report(self, request):
        """Get today's sales summary"""
        tenant = request.user.tenant
        today = timezone.now().date()
        
        bills = Bill.objects.filter(
            tenant=tenant,
            created_at__date=today
        ).aggregate(
            total_sales=Sum('total_amount'),
            bill_count=Count('id')
        )
        
        payments = Payment.objects.filter(
            bill__tenant=tenant,
            created_at__date=today
        ).aggregate(
            total_payments=Sum('amount'),
            payment_count=Count('id')
        )
        
        return Response({
            'date': today,
            'sales': {
                'total': bills['total_sales'] or 0,
                'count': bills['bill_count'] or 0
            },
            'payments': {
                'total': payments['total_payments'] or 0,
                'count': payments['payment_count'] or 0
            }
        })
    
    @action(detail=False, methods=['get'], url_path='weekly')
    def weekly_report(self, request):
        """Get this week's sales vs last week"""
        tenant = request.user.tenant
        today = timezone.now().date()
        week_start = today - timedelta(days=today.weekday())
        last_week_start = week_start - timedelta(days=7)
        last_week_end = week_start - timedelta(days=1)
        
        # This week
        this_week = Bill.objects.filter(
            tenant=tenant,
            created_at__date__gte=week_start
        ).aggregate(
            total_sales=Sum('total_amount'),
            bill_count=Count('id')
        )
        
        # Last week
        last_week = Bill.objects.filter(
            tenant=tenant,
            created_at__date__gte=last_week_start,
            created_at__date__lte=last_week_end
        ).aggregate(
            total_sales=Sum('total_amount'),
            bill_count=Count('id')
        )
        
        return Response({
            'this_week': {
                'start_date': week_start,
                'sales': this_week['total_sales'] or 0,
                'bill_count': this_week['bill_count'] or 0
            },
            'last_week': {
                'start_date': last_week_start,
                'end_date': last_week_end,
                'sales': last_week['total_sales'] or 0,
                'bill_count': last_week['bill_count'] or 0
            }
        })
    
    @action(detail=False, methods=['get'], url_path='monthly')
    def monthly_report(self, request):
        """Get monthly sales breakdown"""
        tenant = request.user.tenant
        
        # Last 12 months
        monthly_data = []
        for i in range(12):
            month_start = timezone.now().date().replace(day=1) - timedelta(days=i*30)
            month_end = month_start.replace(day=28) + timedelta(days=4)  # Last day of month
            month_end = month_end - timedelta(days=month_end.day)
            
            sales = Bill.objects.filter(
                tenant=tenant,
                created_at__date__gte=month_start,
                created_at__date__lte=month_end
            ).aggregate(
                total=Sum('total_amount'),
                count=Count('id')
            )
            
            monthly_data.append({
                'month': month_start.strftime('%Y-%m'),
                'sales': sales['total'] or 0,
                'bill_count': sales['count'] or 0
            })
        
        return Response({'monthly': monthly_data[::-1]})  # Reverse to show oldest first
    
    @action(detail=False, methods=['get'], url_path='workers')
    def worker_report(self, request):
        """Get per-worker sales comparison"""
        tenant = request.user.tenant
        
        worker_sales = Bill.objects.filter(
            tenant=tenant
        ).values('created_by__username').annotate(
            total_sales=Sum('total_amount'),
            bill_count=Count('id')
        ).order_by('-total_sales')
        
        return Response({
            'workers': list(worker_sales)
        })
    
    @action(detail=False, methods=['get'], url_path='stock')
    def stock_report(self, request):
        """Get current stock levels + low stock alerts"""
        tenant = request.user.tenant
        
        products = Product.objects.filter(tenant=tenant).values(
            'name', 'current_stock', 'min_stock_level', 'max_stock_level', 'selling_price'
        ).annotate(
            stock_value=F('current_stock') * F('selling_price'),
            status=Case(
                When(current_stock__lte=F('min_stock_level'), then=Value('low_stock')),
                When(current_stock__gte=F('max_stock_level'), then=Value('overstock')),
                default=Value('normal'),
                output_field=CharField()
            )
        ).order_by('current_stock')
        
        from django.db.models import Case, When, Value, CharField
        
        return Response({
            'products': list(products)
        })
    
    @action(detail=False, methods=['get'], url_path='outstanding')
    def outstanding_report(self, request):
        """Get all customers with outstanding balances"""
        tenant = request.user.tenant
        
        customers = Customer.objects.filter(
            tenant=tenant,
            outstanding_balance__gt=0
        ).order_by('-outstanding_balance')
        
        return Response({
            'customers': CustomerSerializer(customers, many=True).data
        })
    
    @action(detail=False, methods=['get'])
    def sales_summary(self, request):
        """Get sales summary by period"""
        tenant = request.user.tenant
        period = request.query_params.get('period', 'month')  # day, week, month, year
        
        # This is a simplified version - in production you'd use proper date filtering
        bills = Bill.objects.filter(tenant=tenant).values('created_at__date').annotate(
            total_sales=Sum('total_amount'),
            bill_count=Count('id')
        ).order_by('-created_at__date')[:30]  # Last 30 days
        
        return Response({
            'period': period,
            'data': list(bills)
        })
    
    @action(detail=False, methods=['get'])
    def inventory_report(self, request):
        """Get inventory status report"""
        tenant = request.user.tenant
        
        products = Product.objects.filter(tenant=tenant).values(
            'name', 'current_stock', 'min_stock_level', 'max_stock_level', 'selling_price'
        ).annotate(
            stock_value=F('current_stock') * F('selling_price')
        )
        
        return Response({
            'products': list(products)
        })
