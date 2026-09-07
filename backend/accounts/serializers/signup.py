from rest_framework import serializers
from ..models import User, Tenant


class SignupSerializer(serializers.Serializer):
    """Serializer for user signup"""
    
    email = serializers.EmailField(
        required=True,
        error_messages={
            'required': 'Email is required.',
            'invalid': 'Invalid email format.'
        }
    )
    
    password = serializers.CharField(
        write_only=True,
        required=True,
        min_length=8,
        error_messages={
            'required': 'Password is required.',
            'min_length': 'Password must be at least 8 characters long.'
        }
    )
    
    password_confirm = serializers.CharField(
        write_only=True,
        required=True,
        error_messages={
            'required': 'Password confirmation is required.'
        }
    )
    
    first_name = serializers.CharField(
        max_length=150,
        required=False,
        allow_blank=True
    )
    
    last_name = serializers.CharField(
        max_length=150,
        required=False,
        allow_blank=True
    )
    
    tenant_id = serializers.IntegerField(
        required=True,
        error_messages={
            'required': 'Tenant ID is required.',
            'invalid': 'Invalid tenant ID.'
        }
    )
    
    def validate_email(self, value):
        """Check if email already exists"""
        value = value.lower()
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError('Email already registered.')
        return value
    
    def validate_tenant_id(self, value):
        """Check if tenant exists and is active"""
        try:
            tenant = Tenant.api_objects.get(id=value, is_active=True)
        except Tenant.DoesNotExist:
            raise serializers.ValidationError('Invalid or inactive tenant.')
        return value
    
    def validate(self, data):
        """Validate password confirmation"""
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError({'password': 'Passwords do not match.'})
        return data
