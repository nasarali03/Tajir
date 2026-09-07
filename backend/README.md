# SqRide - Multitenant Authentication System

A Django-based multitenant application with super admin, tenant admin, and user roles. This project implements a complete authentication and authorization system using Django REST Framework and JWT tokens.

## Project Structure

```
sqride/
├── accounts/                           # Main accounts app
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py                    # Custom User model
│   │   └── tenant.py                  # Tenant model
│   ├── views/
│   │   ├── __init__.py
│   │   ├── login.py                   # Login view
│   │   ├── signup.py                  # Signup view
│   │   └── logout.py                  # Logout view
│   ├── serializers/
│   │   ├── __init__.py
│   │   ├── login.py                   # Login serializer
│   │   ├── signup.py                  # Signup serializer
│   │   ├── user.py                    # User serializer
│   │   └── tenant.py                  # Tenant serializer
│   ├── helpers/
│   │   ├── __init__.py
│   │   └── user_helpers.py            # Helper functions
│   ├── management/
│   │   ├── commands/
│   │   │   ├── __init__.py
│   │   │   └── create_super_admin.py  # Create super admin command
│   ├── migrations/
│   ├── admin.py                       # Django admin configuration
│   ├── apps.py                        # App configuration
│   ├── urls.py                        # App URL patterns
│   └── __init__.py
├── sqride_config/                     # Project configuration
│   ├── settings.py                    # Django settings
│   ├── urls.py                        # Main URL patterns
│   ├── wsgi.py
│   └── asgi.py
├── manage.py
└── db.sqlite3
```

## Models

### User Model
Custom user model extending Django's `AbstractUser` with the following fields:
- **email**: Unique email address (used for authentication)
- **role**: User role - `super_admin`, `tenant_admin`, or `user`
- **tenant**: Foreign key to Tenant (null for super admin)
- **is_active**: Whether the user account is active
- **created_at**: Timestamp when user was created
- **updated_at**: Timestamp when user was last updated

### Tenant Model
Represents a separate organization/company in the system:
- **name**: Unique tenant name
- **slug**: URL-friendly slug (auto-generated)
- **description**: Description of the tenant
- **status**: Active, Inactive, or Suspended
- **is_active**: Whether the tenant is active
- **created_at**: Timestamp when tenant was created
- **updated_at**: Timestamp when tenant was last updated

## API Endpoints

All endpoints are prefixed with `/api/accounts/`

### Authentication Endpoints

#### 1. Login
**POST** `/api/accounts/login/`

Request body:
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

Response (200 OK):
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "username": "user",
    "first_name": "John",
    "last_name": "Doe",
    "role": "user",
    "tenant_id": 1
  }
}
```

#### 2. Signup
**POST** `/api/accounts/signup/`

Request body:
```json
{
  "email": "newuser@example.com",
  "password": "SecurePassword123!",
  "password_confirm": "SecurePassword123!",
  "first_name": "Jane",
  "last_name": "Doe",
  "tenant_id": 1
}
```

Response (201 Created):
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 2,
    "email": "newuser@example.com",
    "username": "newuser",
    "first_name": "Jane",
    "last_name": "Doe",
    "role": "user",
    "tenant_id": 1
  }
}
```

#### 3. Logout
**POST** `/api/accounts/logout/`

Headers:
```
Authorization: Bearer {access_token}
```

Request body:
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

Response (200 OK):
```json
{
  "detail": "Successfully logged out."
}
```

## Management Commands

### Create Super Admin
Create a super admin user for the system using the Django management command:

```bash
python manage.py create_super_admin
```

Or with arguments:
```bash
python manage.py create_super_admin --email admin@sqride.com --password SuperPassword123! --first-name Admin --last-name User
```

The command will:
1. Create a new user with super admin privileges
2. Set the role to `super_admin`
3. Set tenant to `None` (super admin is not associated with any tenant)

## Installation & Setup

1. **Clone the repository**
```bash
git clone <repo-url>
cd sqride
```

2. **Create a virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install django djangorestframework djangorestframework-simplejwt
```

4. **Run migrations**
```bash
python manage.py migrate
```

5. **Create a super admin user**
```bash
python manage.py create_super_admin
```

6. **Run the development server**
```bash
python manage.py runserver
```

7. **Access Django Admin**
Navigate to `http://localhost:8000/admin/` and log in with your super admin credentials.

## User Roles & Flow

### 1. Super Admin
- Created via Django management command (`create_super_admin`)
- Can access Django admin panel
- Will be able to create tenant admins (future API)
- Not associated with any tenant
- Full system access

### 2. Tenant Admin
- Created by super admin through admin panel (future API)
- Associated with a specific tenant
- Can manage users within their tenant
- Limited to tenant-specific operations

### 3. Regular User
- Created via the `/api/accounts/signup/` endpoint
- Associated with a specific tenant
- Can only perform operations within their tenant

## JWT Authentication

The system uses JWT (JSON Web Tokens) for API authentication:

- **Access Token**: Used for authenticating API requests (1 hour lifetime)
- **Refresh Token**: Used to obtain new access tokens (7 days lifetime)

### Using Access Token
Include in request header:
```
Authorization: Bearer {access_token}
```

### Refreshing Token
Send the refresh token to obtain a new access token:
```bash
POST /api/token/refresh/
{
  "refresh": "{refresh_token}"
}
```

## Helper Functions

Located in `accounts/helpers/user_helpers.py`:

### 1. `generate_username(email)`
Generates a unique username from an email address.
```python
from accounts.helpers import generate_username
username = generate_username('user@example.com')  # Returns 'user' or 'user_1'
```

### 2. `validate_password_strength(password)`
Validates password strength based on security criteria.
```python
from accounts.helpers import validate_password_strength
is_valid, message = validate_password_strength('MyPassword123!')
```

Password requirements:
- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one digit
- At least one special character

## Django Admin Interface

The Django admin panel is fully configured for managing users and tenants:

- **Tenants**: View, create, edit, and manage all tenants
- **Users**: View, create, edit, and manage all users with role assignment

Access via: `http://localhost:8000/admin/`

## Future Enhancements

- [ ] API endpoints for super admin to create tenant admins
- [ ] Permission system for role-based access control (RBAC)
- [ ] Email verification for new users
- [ ] Password reset functionality
- [ ] User profile management APIs
- [ ] Audit logging for all actions
- [ ] Two-factor authentication (2FA)
- [ ] API rate limiting and throttling

## Configuration Files

### settings.py Configuration

Key settings added:
- `AUTH_USER_MODEL = 'accounts.User'` - Use custom User model
- `REST_FRAMEWORK` - DRF configuration with JWT authentication
- `SIMPLE_JWT` - JWT token configuration

## Database

Currently using SQLite for development. For production, update the `DATABASES` setting in `settings.py` to use PostgreSQL, MySQL, or other production databases.

## Running Tests

To create and run tests (to be implemented):
```bash
python manage.py test accounts
```

## Contributing

Follow these guidelines when adding new functionality:
1. Keep models in `models/` directory with separate files
2. Keep views in `views/` directory with separate files per functionality
3. Keep serializers in `serializers/` directory with separate files
4. Add helper functions to `helpers/` directory
5. Add management commands to `management/commands/` directory
6. Update this README with any new endpoints or features
7. Register new models in `admin.py`

## License

This project is licensed under the MIT License.

## Support

For issues or questions, please contact the development team.
