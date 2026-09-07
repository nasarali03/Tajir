from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from django.db import transaction

User = get_user_model()


class Command(BaseCommand):
    help = 'Create a super admin user for the system'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--email',
            type=str,
            default='nasar.ali@tajir.com',
            help='Email address of the super admin'
        )
        parser.add_argument(
            '--password',
            type=str,
            default='Pass@12345',
            help='Password for the super admin'
        )
        parser.add_argument(
            '--username',
            type=str,
            default='nasar.ali',
            help='Username for the super admin (defaults to email if not provided)'
        )
        parser.add_argument(
            '--first-name',
            type=str,
            default='Nasar',
            help='First name of the super admin'
        )
        parser.add_argument(
            '--last-name',
            type=str,
            default='Ali',
            help='Last name of the super admin'
        )
    
    def handle(self, *args, **options):
        email = options.get('email')
        password = options.get('password')
        username = options.get('username')
        first_name = options.get('first_name', '')
        last_name = options.get('last_name', '')
        
        # Prompt for email if not provided
        if not email:
            email = input('Enter super admin email: ').strip()
        
        # Prompt for password if not provided
        if not password:
            from getpass import getpass
            password = getpass('Enter super admin password: ')
            password_confirm = getpass('Confirm password: ')
            if password != password_confirm:
                raise CommandError('Passwords do not match.')
        
        # Check if email already exists
        if User.objects.filter(email=email).exists():
            raise CommandError(f'User with email {email} already exists.')
        
        try:
            with transaction.atomic():
                # Create super admin user using the standard abstract user manager
                user = User.objects.create_superuser(
                    email=email,
                    username=username or email.split('@')[0],  # Use email prefix as username if not provided
                    password=password,
                    first_name=first_name,
                    last_name=last_name,
                    role=User.UserRole.SUPER_ADMIN,
                    tenant=None,
                    is_active=True,
                )
                
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Super admin user created successfully!\n'
                        f'Email: {email}\n'
                        f'Username: {user.username}'
                    )
                )
        except Exception as e:
            raise CommandError(f'Error creating super admin: {str(e)}')
