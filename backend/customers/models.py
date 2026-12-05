from django.db import models
from django.core.validators import MinValueValidator
from core.models import TenantModel


class Customer(TenantModel):
    """
    Customer model for managing wholesale customers.
    """
    
    name = models.CharField(
        max_length=200,
        help_text='Customer full name'
    )
    
    phone = models.CharField(
        max_length=20,
        help_text='Customer phone number'
    )
    
    area = models.CharField(
        max_length=100,
        blank=True,
        help_text='Customer area/location'
    )
    
    credit_limit = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        help_text='Credit limit for this customer'
    )
    
    outstanding_balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        help_text='Current outstanding balance'
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text='Is this customer active'
    )
    
    class Meta:
        db_table = 'customers'
        ordering = ['name']
        verbose_name = 'Customer'
        verbose_name_plural = 'Customers'
        constraints = [
            models.UniqueConstraint(fields=['tenant', 'phone'], name='uniq_customer_phone_per_tenant'),
        ]
        indexes = [
            models.Index(fields=['tenant', 'name']),
            models.Index(fields=['tenant', 'phone']),
            models.Index(fields=['tenant', 'area']),
            models.Index(fields=['tenant', 'is_active']),
            models.Index(fields=['tenant', 'outstanding_balance']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.phone})"
    
    @property
    def available_credit(self):
        """Calculate available credit"""
        return self.credit_limit - self.outstanding_balance
    
    @property
    def has_credit_limit(self):
        """Check if customer has a credit limit set"""
        return self.credit_limit > 0
    
    @property
    def is_over_credit_limit(self):
        """Check if customer is over their credit limit"""
        return self.outstanding_balance > self.credit_limit
