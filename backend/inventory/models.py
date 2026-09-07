from decimal import Decimal
from math import ceil

from time import timezone
from django.db import models
from django.core.validators import MinValueValidator
from core.models import TenantModel


class Product(TenantModel):
    """
    Product model for inventory management.
    Supports pack and carton pricing only.
    """
    
    UNIT_CHOICES = [
        ('pack', 'Pack'),
        ('carton', 'Carton'),
    ]
    
    name = models.CharField(
        max_length=200,
        help_text='Product name'
    )
    
    category = models.CharField(
        max_length=100,
        blank=True,
        help_text='Product category (optional)'
    )
    
    unit_type = models.CharField(
        max_length=20,
        choices=UNIT_CHOICES,
        default='pack',
        help_text='Packaging type for this product (pack or carton)'
    )
    
    units_per_pack = models.IntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        help_text='Number of single units in one pack'
    )
    
    packs_per_carton = models.IntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        help_text='Number of packs in one carton'
    )
    
    buy_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text='Purchase price per pack (unit/carton prices are derived automatically)'
    )
    
    sell_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text='Selling price per pack (unit/carton prices are derived automatically)'
    )
    
    stock_quantity = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text='Current stock quantity in cartons'
    )
    
    low_stock_threshold = models.IntegerField(
        default=10,
        validators=[MinValueValidator(0)],
        help_text='Low stock alert threshold in cartons'
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text='Is this product active for sale'
    )
    
    # created_at = models.DateTimeField(auto_now_add=True)
    # updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        db_table = 'products'
        ordering = ['name']
        verbose_name = 'Product'
        verbose_name_plural = 'Products'
        indexes = [
            models.Index(fields=['tenant', 'name']),
            models.Index(fields=['tenant', 'category']),
            models.Index(fields=['tenant', 'is_active']),
            models.Index(fields=['tenant', 'stock_quantity']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.get_unit_type_display()})"
    
    @property
    def is_low_stock(self):
        """Check if product is below low stock threshold"""
        return self.stock_quantity <= self.low_stock_threshold

    @property
    def buy_price_per_unit(self):
        """Derived buy price for one single base unit."""
        if self.units_per_pack <= 0:
            return self.buy_price
        return self.buy_price / Decimal(self.units_per_pack)

    @property
    def sell_price_per_unit(self):
        """Derived sell price for one single base unit."""
        if self.units_per_pack <= 0:
            return self.sell_price
        return self.sell_price / Decimal(self.units_per_pack)

    @property
    def buy_price_per_carton(self):
        """Derived buy price for one carton."""
        return self.buy_price * self.packs_per_carton

    @property
    def sell_price_per_carton(self):
        """Derived sell price for one carton."""
        return self.sell_price * self.packs_per_carton
    
    def get_units_in_pack(self):
        """Get number of base units in one pack"""
        return self.units_per_pack
    
    def get_units_in_carton(self):
        """Get number of base units in one carton"""
        return self.units_per_pack * self.packs_per_carton

    def get_cartons_needed_for_sale(self, quantity, unit_type='pack'):
        """Return the whole-carton count required to cover a sale."""
        qty = int(quantity)
        if qty <= 0:
            return 0

        normalized_type = str(unit_type or 'single').lower()
        if normalized_type == 'carton':
            return qty
        if normalized_type == 'pack':
            return ceil(qty / self.packs_per_carton)
        units_in_carton = self.units_per_pack * self.packs_per_carton
        return ceil(qty / units_in_carton)


class StockMovement(TenantModel):
    """
    Stock movement tracking for inventory changes.
    """
    
    MOVEMENT_CHOICES = [
        ('stock_in', 'Stock In'),
        ('sale', 'Sale'),
        ('adjustment', 'Adjustment'),
        ('correction', 'Correction'),
    ]
    
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='stock_movements',
        help_text='Product for this stock movement'
    )
    
    movement_type = models.CharField(
        max_length=20,
        choices=MOVEMENT_CHOICES,
        help_text='Type of stock movement'
    )
    
    quantity = models.IntegerField(
        help_text='Quantity moved (positive = in, negative = out)'
    )
    
    reference_bill = models.ForeignKey(
        'billing.Bill',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='stock_movements',
        help_text='Related bill if this is a sale'
    )
    
    performed_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='stock_movements',
        help_text='User who performed this movement'
    )
    
    notes = models.TextField(
        blank=True,
        help_text='Additional notes about the movement'
    )
    
    class Meta:
        db_table = 'stock_movements'
        ordering = ['-created_at']
        verbose_name = 'Stock Movement'
        verbose_name_plural = 'Stock Movements'
        indexes = [
            models.Index(fields=['tenant', 'product', 'created_at']),
            models.Index(fields=['tenant', 'movement_type']),
            models.Index(fields=['tenant', 'performed_by']),
        ]
    
    def __str__(self):
        return f"{self.product.name} - {self.get_movement_type_display()} ({self.quantity})"
