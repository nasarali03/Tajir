from django.db import models
from django.core.validators import MinValueValidator
from core.models import TenantModel


class Bill(TenantModel):
    """
    Bill model for sales transactions.
    Contains customer, items, and payment information.
    """
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('corrected', 'Corrected'),
        ('cancelled', 'Cancelled'),
    ]
    
    customer = models.ForeignKey(
        'customers.Customer',
        on_delete=models.CASCADE,
        related_name='bills',
        help_text='Customer for this bill'
    )
    
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='created_bills',
        help_text='User who created this bill'
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        help_text='Current status of the bill'
    )
    
    total_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text='Total amount of the bill'
    )
    
    paid_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        help_text='Amount paid so far'
    )
    
    notes = models.TextField(
        blank=True,
        help_text='Additional notes for the bill'
    )
    
    whatsapp_sent = models.BooleanField(
        default=False,
        help_text='Whether WhatsApp notification was sent'
    )
    
    class Meta:
        db_table = 'bills'
        ordering = ['-created_at']
        verbose_name = 'Bill'
        verbose_name_plural = 'Bills'
        indexes = [
            models.Index(fields=['tenant', 'customer']),
            models.Index(fields=['tenant', 'created_by']),
            models.Index(fields=['tenant', 'status']),
            models.Index(fields=['tenant', 'created_at']),
        ]
    
    def __str__(self):
        return f"Bill #{self.id} - {self.customer.name} - {self.total_amount}"
    
    @property
    def outstanding_amount(self):
        """Calculate outstanding amount"""
        return self.total_amount - self.paid_amount
    
    @property
    def is_paid(self):
        """Check if bill is fully paid"""
        return self.outstanding_amount <= 0


class BillItem(models.Model):
    """
    Individual items within a bill.
    NOT a TenantModel since it belongs to a Bill which is already tenant-scoped.
    """
    
    bill = models.ForeignKey(
        Bill,
        on_delete=models.CASCADE,
        related_name='items',
        help_text='Bill this item belongs to'
    )
    
    product = models.ForeignKey(
        'inventory.Product',
        on_delete=models.CASCADE,
        related_name='bill_items',
        help_text='Product being sold'
    )
    
    quantity = models.IntegerField(
        validators=[MinValueValidator(1)],
        help_text='Quantity sold in base units'
    )
    
    unit_type = models.CharField(
        max_length=20,
        help_text='Unit type used for sale (single/pack/carton)'
    )
    
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text='Price per unit at time of sale'
    )
    
    total_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text='Total price for this item (quantity * unit_price)'
    )
    
    class Meta:
        db_table = 'bill_items'
        verbose_name = 'Bill Item'
        verbose_name_plural = 'Bill Items'
        indexes = [
            models.Index(fields=['bill', 'product']),
        ]
    
    def __str__(self):
        return f"{self.product.name} x{self.quantity} ({self.unit_type})"


class Payment(TenantModel):
    """
    Payment records for customer payments.
    """
    
    customer = models.ForeignKey(
        'customers.Customer',
        on_delete=models.CASCADE,
        related_name='payments',
        help_text='Customer making the payment'
    )
    
    bill = models.ForeignKey(
        Bill,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='payments',
        help_text='Bill this payment is for (optional)'
    )
    
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        help_text='Payment amount'
    )
    
    received_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='received_payments',
        help_text='User who received this payment'
    )
    
    notes = models.TextField(
        blank=True,
        help_text='Payment notes or reference'
    )
    
    class Meta:
        db_table = 'payments'
        ordering = ['-created_at']
        verbose_name = 'Payment'
        verbose_name_plural = 'Payments'
        indexes = [
            models.Index(fields=['tenant', 'customer']),
            models.Index(fields=['tenant', 'bill']),
            models.Index(fields=['tenant', 'received_by']),
            models.Index(fields=['tenant', 'created_at']),
        ]
    
    def __str__(self):
        bill_ref = f" for Bill #{self.bill.id}" if self.bill else ""
        return f"Payment: {self.customer.name} - {self.amount}{bill_ref}"
