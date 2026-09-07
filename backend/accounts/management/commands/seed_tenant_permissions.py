from django.core.management.base import BaseCommand

from accounts.models.tenant import Permission


class Command(BaseCommand):
    help = 'Create default permission catalog entries for the system.'

    def handle(self, *args, **options):
        defaults = [
            {
                'code': 'can_create_users',
                'name': 'Create Users',
                'description': 'Allows creating tenant users.',
                'category': Permission.Category.WORKERS,
            },
            {
                'code': 'can_view_reports',
                'name': 'View Reports',
                'description': 'Allows viewing reports.',
                'category': Permission.Category.REPORTS,
            },
            {
                'code': 'can_manage_customers',
                'name': 'Manage Customers',
                'description': 'Allows managing customers.',
                'category': Permission.Category.CUSTOMERS,
            },
            {
                'code': 'can_view_bills',
                'name': 'View Bills',
                'description': 'Allows viewing bills.',
                'category': Permission.Category.BILLING,
            },
            {
                'code': 'can_create_bills',
                'name': 'Create Bills',
                'description': 'Allows creating bills.',
                'category': Permission.Category.BILLING,
            },
        ]

        created = 0
        for permission in defaults:
            obj, was_created = Permission.objects.get_or_create(
                code=permission['code'],
                defaults={
                    'name': permission['name'],
                    'description': permission['description'],
                    'category': permission['category'],
                    'is_active': True,
                },
            )
            if was_created:
                created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Seeded permission catalogue. Created {created} new permission record(s).'
            )
        )
