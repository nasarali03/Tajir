from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from rest_framework.permissions import IsAuthenticated
from core.permissions import HasWorkerPermission
from .use_cases.get_dashboard_summary_use_case import GetDashboardSummaryUseCase
from .use_cases.get_daily_report_use_case import GetDailyReportUseCase
from .use_cases.get_weekly_report_use_case import GetWeeklyReportUseCase
from .use_cases.get_monthly_report_use_case import GetMonthlyReportUseCase
from .use_cases.get_worker_report_use_case import GetWorkerReportUseCase
from .use_cases.get_stock_report_use_case import GetStockReportUseCase
from .use_cases.get_outstanding_report_use_case import GetOutstandingReportUseCase
from .use_cases.get_sales_summary_use_case import GetSalesSummaryUseCase
from .use_cases.get_inventory_report_use_case import GetInventoryReportUseCase
from .use_cases.get_top_products_use_case import GetTopProductsUseCase


class ReportsViewSet(viewsets.ViewSet):
    """ViewSet for various business reports"""

    permission_classes = [IsAuthenticated, HasWorkerPermission]
    required_permission = 'can_view_reports'

    @action(detail=False, methods=['get'])
    def dashboard(self, request):
        """Get dashboard summary data"""
        return Response(GetDashboardSummaryUseCase().execute(request.user.tenant))

    @action(detail=False, methods=['get'], url_path='daily')
    def daily_report(self, request):
        """Get today's sales summary"""
        return Response(GetDailyReportUseCase().execute(request.user.tenant))

    @action(detail=False, methods=['get'], url_path='weekly')
    def weekly_report(self, request):
        """Get this week's sales vs last week"""
        return Response(GetWeeklyReportUseCase().execute(request.user.tenant))

    @action(detail=False, methods=['get'], url_path='monthly')
    def monthly_report(self, request):
        """Get monthly sales breakdown"""
        return Response(GetMonthlyReportUseCase().execute(request.user.tenant))

    @action(detail=False, methods=['get'], url_path='workers')
    def worker_report(self, request):
        """Get per-worker sales comparison"""
        return Response(GetWorkerReportUseCase().execute(request.user.tenant, request.query_params.get('period', 'month')))

    @action(detail=False, methods=['get'], url_path='stock')
    def stock_report(self, request):
        """Get current stock levels + low stock alerts"""
        return Response(GetStockReportUseCase().execute(request.user.tenant))

    @action(detail=False, methods=['get'], url_path='outstanding')
    def outstanding_report(self, request):
        """Get all customers with outstanding balances"""
        return Response(GetOutstandingReportUseCase().execute(request.user.tenant))

    @action(detail=False, methods=['get'])
    def sales_summary(self, request):
        """Get sales summary by period"""
        period = request.query_params.get('period', 'month')  # day, week, month, year
        return Response(GetSalesSummaryUseCase().execute(request.user.tenant, period))

    @action(detail=False, methods=['get'], url_path='top-products')
    def top_products(self, request):
        """Best-selling products by revenue for the period"""
        return Response(GetTopProductsUseCase().execute(request.user.tenant, request.query_params.get('period', 'month')))

    @action(detail=False, methods=['get'])
    def inventory_report(self, request):
        """Get inventory status report"""
        return Response(GetInventoryReportUseCase().execute(request.user.tenant))
