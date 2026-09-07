# Quick Start Guide - SqRide Authentication System

## Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

## Step 1: Setup Project Environment

```bash
# Navigate to project directory
cd sqride

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

## Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 3: Database Setup

```bash
# Create migrations (usually already created)
python manage.py makemigrations

# Apply migrations
python manage.py migrate
```

## Step 4: Create Super Admin User

```bash
# Interactive mode
python manage.py create_super_admin

# Or with arguments
python manage.py create_super_admin \
  --email admin@sqride.com \
  --password MySecurePassword123! \
  --first-name Admin \
  --last-name User
```

## Step 5: Create a Test Tenant

Access Django admin and create a tenant:

1. Start the development server:
   ```bash
   python manage.py runserver
   ```

2. Go to `http://localhost:8000/admin/`

3. Log in with your super admin credentials

4. Navigate to Tenants and click "Add Tenant"

5. Fill in:
   - Name: "Test Company"
   - Description: "Test tenant"
   - Status: Active
   - Is Active: ✓

## Step 6: Test the APIs

### 1. Login as Super Admin
```bash
curl -X POST http://localhost:8000/api/accounts/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@sqride.com",
    "password": "MySecurePassword123!"
  }'
```

### 2. Signup a New User
```bash
curl -X POST http://localhost:8000/api/accounts/signup/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "UserPassword123!",
    "password_confirm": "UserPassword123!",
    "first_name": "John",
    "last_name": "Doe",
    "tenant_id": 1
  }'
```

### 3. Logout
```bash
curl -X POST http://localhost:8000/api/accounts/logout/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer {your_access_token}" \
  -d '{
    "refresh": "{your_refresh_token}"
  }'
```

## Project Structure Overview

```
accounts/
├── models/          # Database models (User, Tenant)
├── views/           # API views (Login, Signup, Logout)
├── serializers/     # DRF serializers for data validation
├── helpers/         # Utility functions
├── management/      # Django management commands
├── admin.py         # Django admin configuration
├── urls.py          # API URL patterns
└── apps.py          # App configuration
```

## Key Components

### 1. Models
- **User**: Custom user model with roles (super_admin, tenant_admin, user)
- **Tenant**: Organization/company model

### 2. Views (APIs)
- **LoginView**: POST `/api/accounts/login/` - User authentication
- **SignupView**: POST `/api/accounts/signup/` - New user registration
- **LogoutView**: POST `/api/accounts/logout/` - User logout

### 3. Authentication
- Uses JWT tokens for API authentication
- Access token lifetime: 1 hour
- Refresh token lifetime: 7 days

### 4. Admin Interface
- Full Django admin support
- Manage users and tenants from admin panel
- Create super admin users via management command

## Common Tasks

### Create a Tenant Admin
1. Go to Django admin
2. Navigate to Users
3. Click "Add User"
4. Fill in user details
5. Set Role to "Tenant Admin"
6. Select the Tenant
7. Check "Staff status" to allow admin access
8. Save

### Reset Database (Development Only)
```bash
# Delete all data and start fresh
python manage.py flush

# Then recreate super admin
python manage.py create_super_admin
```

### View Database with Django Shell
```bash
python manage.py shell
>>> from accounts.models import User, Tenant
>>> User.objects.all()
>>> Tenant.objects.all()
```

## Troubleshooting

### Issue: "No such table: accounts_user"
**Solution**: Run migrations
```bash
python manage.py migrate
```

### Issue: "No module named 'rest_framework'"
**Solution**: Install dependencies
```bash
pip install -r requirements.txt
```

### Issue: "Super admin creation failed"
**Solution**: Check if user with that email already exists
```bash
python manage.py shell
>>> from accounts.models import User
>>> User.objects.filter(email='admin@sqride.com').delete()
```

## Next Steps

1. **Create Additional Tenants**: Use Django admin to create more tenants
2. **Create Tenant Admins**: Set up tenant administrators
3. **Create Regular Users**: Signup new users for each tenant
4. **Build Frontend**: Create a UI using your preferred framework
5. **Implement Permissions**: Add role-based access control (RBAC)

## Security Notes

- Change `SECRET_KEY` in settings.py before production deployment
- Use environment variables for sensitive data (.env file)
- Never commit `.env` file to version control
- Use HTTPS in production
- Implement rate limiting for API endpoints
- Add CSRF protection for form submissions

## Support & Documentation

- Django Documentation: https://docs.djangoproject.com/
- Django REST Framework: https://www.django-rest-framework.org/
- JWT Documentation: https://django-rest-framework-simplejwt.readthedocs.io/

## Development Tips

1. **Use Django Shell for Testing**
   ```bash
   python manage.py shell
   >>> from accounts.models import User
   >>> user = User.objects.first()
   >>> user.is_super_admin()
   ```

2. **Check Logs**
   ```bash
   # Terminal will show all API requests and errors
   ```

3. **Access Django Admin**
   - URL: http://localhost:8000/admin/
   - Uses Django's built-in admin interface

4. **API Testing Tools**
   - Postman: GUI-based API testing
   - cURL: Command-line API testing
   - Insomnia: Alternative to Postman

Happy coding! 🚀
