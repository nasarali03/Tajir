# Wholesale SaaS — Copilot Development Prompt

## Project Overview
I am building a multi-tenant wholesale business management SaaS called **Tajir** (or similar name).
It is built with **Django + Django REST Framework** backend and **React** frontend.
The target users are wholesale distributors in Pakistan who currently manage everything on paper.

---

## What I Have Already Built
- Custom Django `User` model with roles
- Basic login system with JWT authentication
- Super admin = Django Admin (`is_superuser=True`) — this is me, the developer
- Tenant + Tenant Admin created together in one payload by the super admin
- Tenant admin can create their own workers (users scoped to their tenant)
- Basic permission flags exist (is_superuser, is_tenant_admin, etc.)

---

## Tech Stack
- **Backend:** Python, Django 5, Django REST Framework
- **Database:** PostgreSQL
- **Auth:** JWT (djangorestframework-simplejwt)
- **Frontend:** React (mobile-first)
- **Hosting:** Railway.app
- **Notifications:** WhatsApp Business API or local Pakistan SMS provider

---

## System Architecture

### User Hierarchy (3 levels)
```
Level 1: Super Admin (me)
         → Django Admin panel (/admin/)
         → is_superuser=True
         → Creates Tenants + Tenant Admins in one API payload
         → Can see ALL data across ALL tenants
         → Never interacts with the business app UI

Level 2: Tenant Admin (Business Owner e.g. my uncle)
         → role = 'owner'
         → Has their own dashboard UI
         → Full control within their OWN tenant only
         → Creates and manages their workers
         → Assigns permissions to workers
         → Views all reports for their business

Level 3: Workers (Shop staff)
         → role = 'worker' or 'manager'
         → Access controlled by WorkerPermission flags
         → Can only see data within their own tenant
         → Cannot see other workers' data unless permitted
```

### Tenant Isolation Rule
**EVERY database query must be scoped to the current tenant.**
No user should ever see another tenant's data, even if they guess a URL or ID.

---

## What I Need You to Help Me Build Next

### STEP 1 — Tenant Middleware (build this FIRST)
Create `middleware.py` with a `TenantMiddleware` class that:
- Reads `request.user.tenant` after JWT auth
- Stores it in thread-local storage
- Makes it available via a `get_current_tenant()` helper function
- Skips tenant scoping for superusers
- Register it in `settings.py` MIDDLEWARE list after auth middleware

Also create a `TenantModel` abstract base class in `models.py`:
- Has a `tenant` ForeignKey field
- Has a custom `TenantManager` that automatically filters all querysets by current tenant
- Has an `all_objects = models.Manager()` for unscoped admin use
- Has `created_at = DateTimeField(auto_now_add=True)`
- All business models will inherit from this

---

### STEP 2 — WorkerPermission Model
Create a `WorkerPermission` model with these exact fields:
```python
user                  = OneToOneField(User, related_name='worker_permission')
tenant                = ForeignKey(Tenant)

# Billing
can_create_bill       = BooleanField(default=True)
can_view_all_bills    = BooleanField(default=False)
can_request_correction= BooleanField(default=True)

# Stock
can_view_stock        = BooleanField(default=False)
can_record_stock_in   = BooleanField(default=False)

# Customers
can_manage_customers  = BooleanField(default=False)
can_view_balances     = BooleanField(default=False)

# Reports
can_view_reports      = BooleanField(default=False)
```

Also write a Django `post_save` signal on the User model:
- When a new worker/manager user is created, automatically create their `WorkerPermission` record with defaults
- Do NOT create WorkerPermission for superusers or owners

Add a `PATCH /api/users/{id}/permissions/` endpoint:
- Only tenant admin (role='owner') can call this
- Updates WorkerPermission flags for a worker in their tenant
- Cannot update permissions for users outside their tenant

---

### STEP 3 — Core Business Models
Create all of these in `models.py`, all inheriting from `TenantModel`:

```python
class Product(TenantModel):
    name          = CharField(max_length=200)
    category      = CharField(max_length=100, blank=True)
    # Unit types: 'single', 'pack', 'carton'
    unit_type     = CharField(max_length=20, choices=UNIT_CHOICES)
    units_per_pack = IntegerField(default=1)   # e.g. 24 pieces per pack
    packs_per_carton = IntegerField(default=1) # e.g. 12 packs per carton
    buy_price     = DecimalField(max_digits=10, decimal_places=2)
    sell_price    = DecimalField(max_digits=10, decimal_places=2)
    stock_quantity = IntegerField(default=0)   # in base units
    low_stock_threshold = IntegerField(default=10)
    is_active     = BooleanField(default=True)

class Customer(TenantModel):
    name          = CharField(max_length=200)
    phone         = CharField(max_length=20)
    area          = CharField(max_length=100, blank=True)
    credit_limit  = DecimalField(max_digits=12, decimal_places=2, default=0)
    outstanding_balance = DecimalField(max_digits=12, decimal_places=2, default=0)
    is_active     = BooleanField(default=True)

class Bill(TenantModel):
    customer      = ForeignKey(Customer)
    created_by    = ForeignKey(User)           # which worker made the bill
    status        = CharField(choices=['pending','confirmed','corrected','cancelled'])
    total_amount  = DecimalField(max_digits=12, decimal_places=2)
    paid_amount   = DecimalField(max_digits=12, decimal_places=2, default=0)
    notes         = TextField(blank=True)
    whatsapp_sent = BooleanField(default=False)

class BillItem(models.Model):                  # NOT TenantModel — belongs to Bill
    bill          = ForeignKey(Bill, related_name='items')
    product       = ForeignKey(Product)
    quantity      = IntegerField()             # in base units
    unit_type     = CharField(max_length=20)   # what unit was sold in
    unit_price    = DecimalField(max_digits=10, decimal_places=2)
    total_price   = DecimalField(max_digits=12, decimal_places=2)

class StockMovement(TenantModel):
    product       = ForeignKey(Product)
    movement_type = CharField(choices=['stock_in','sale','adjustment','correction'])
    quantity      = IntegerField()             # positive=in, negative=out
    reference_bill = ForeignKey(Bill, null=True, blank=True)
    performed_by  = ForeignKey(User)
    notes         = TextField(blank=True)

class Payment(TenantModel):
    customer      = ForeignKey(Customer)
    bill          = ForeignKey(Bill, null=True, blank=True)
    amount        = DecimalField(max_digits=12, decimal_places=2)
    received_by   = ForeignKey(User)
    notes         = TextField(blank=True)
```

---

### STEP 4 — Permission Classes (permissions.py)
Create these DRF permission classes:

```python
class IsSuperAdmin      # is_superuser=True only
class IsTenantAdmin     # role='owner' only
class IsManagerOrAbove  # role in ['owner', 'manager']
class HasWorkerPermission  # checks WorkerPermission flag
    # Usage: set required_permission = 'can_create_bill' on the ViewSet
```

Rules:
- Superuser bypasses all tenant checks
- Owner bypasses all WorkerPermission checks within their tenant
- Manager and Worker are controlled by WorkerPermission flags
- Any user trying to access another tenant's data gets 403, not 404
  (never reveal that another tenant's data exists)

---

### STEP 5 — API Endpoints to Build

#### Auth (already built — keep as is)
```
POST /api/auth/login/          → returns JWT access + refresh tokens
POST /api/auth/refresh/        → refresh token
POST /api/auth/logout/         → blacklist refresh token
```

#### Tenant Management (super admin only)
```
POST   /api/tenants/           → create tenant + owner user in one payload
GET    /api/tenants/           → list all tenants
PATCH  /api/tenants/{id}/      → update tenant details
DELETE /api/tenants/{id}/      → deactivate tenant
```

Payload for creating a tenant:
```json
{
  "business_name": "Uncle's Wholesale",
  "business_address": "Rawalpindi Market",
  "owner": {
    "first_name": "Ahmed",
    "last_name": "Khan",
    "username": "ahmed_wholesale",
    "password": "securepass123",
    "phone": "03001234567"
  }
}
```

#### User Management (tenant admin only)
```
POST   /api/users/             → create worker (auto-creates WorkerPermission)
GET    /api/users/             → list workers in own tenant
PATCH  /api/users/{id}/        → update worker details
DELETE /api/users/{id}/        → deactivate worker (never hard delete)
PATCH  /api/users/{id}/permissions/  → update WorkerPermission flags
GET    /api/users/{id}/permissions/  → view worker's current permissions
```

#### Products (owner/manager — read for workers)
```
POST   /api/products/          → create product (owner only)
GET    /api/products/          → list + search (?search=bubble&category=gum)
PATCH  /api/products/{id}/     → update price/details (owner only)
DELETE /api/products/{id}/     → soft delete (owner only)
POST   /api/products/{id}/stock-in/  → add stock (manager+)
```

#### Customers
```
POST   /api/customers/         → create customer (manager+)
GET    /api/customers/         → list + search (?search=ahmed)
PATCH  /api/customers/{id}/    → update customer
GET    /api/customers/{id}/ledger/   → full transaction history
POST   /api/customers/{id}/payment/  → record a payment received
```

#### Billing (THE CORE ENDPOINT)
```
POST   /api/bills/             → create + confirm bill (atomic transaction)
GET    /api/bills/             → list bills (owner sees all, worker sees own)
GET    /api/bills/{id}/        → bill detail
POST   /api/bills/{id}/correction-request/  → worker requests correction
PATCH  /api/bills/{id}/approve-correction/  → owner approves correction
```

**The bill creation must be one atomic transaction:**
1. Validate all items have enough stock (select_for_update)
2. Create Bill record
3. Create BillItem records
4. Deduct stock from each Product (use F() expressions)
5. Create StockMovement records (type='sale')
6. Update Customer.outstanding_balance
7. Trigger async WhatsApp message
8. Return created bill with all items

If ANY step fails → rollback everything.

#### Reports (owner + permitted managers)
```
GET /api/reports/daily/        → today's sales summary
GET /api/reports/weekly/       → this week vs last week
GET /api/reports/monthly/      → monthly breakdown
GET /api/reports/workers/      → per-worker sales comparison
GET /api/reports/stock/        → current stock levels + low stock alerts
GET /api/reports/outstanding/  → all customers with outstanding balances
```

---

### STEP 6 — Key Business Logic Rules

1. **No hard deletes ever.** Use `is_active=False` for soft deletes. Bills especially must never be deleted — only corrected with audit trail.

2. **Bill corrections need owner approval.** Worker submits correction request → owner sees it in dashboard → approves or rejects → system applies correction and logs it.

3. **Stock can never go below 0.** If a bill would push stock negative, reject the bill with a clear error: `{"error": "Only 5 units of Product X available, you requested 8"}`.

4. **Customer "in progress" flag.** When a worker starts a bill for a customer, set a 10-minute lock on that customer. Other workers see: `{"warning": "Ahmed is currently being billed by Worker Ali"}`. Auto-release after 10 minutes or when bill is confirmed.

5. **All financial amounts in PKR (Pakistani Rupees).** Store as DecimalField with 2 decimal places. Never use FloatField for money.

6. **Every transaction records who did it.** `created_by = ForeignKey(User)` on every model that involves a transaction. Never allow anonymous transactions.

7. **Tenant data never leaks.** If a user tries to access a resource from another tenant (e.g. GET /api/customers/999/ where customer 999 belongs to another tenant), return 404 — not 403. Never confirm that the resource exists.

---

### STEP 7 — Settings & Project Structure

```
project/
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── apps/
│   ├── accounts/          ← User, Tenant, WorkerPermission models + auth
│   ├── inventory/         ← Product, StockMovement
│   ├── billing/           ← Bill, BillItem, Payment
│   ├── customers/         ← Customer
│   └── reports/           ← Report views only, no models
├── core/
│   ├── middleware.py      ← TenantMiddleware
│   ├── models.py          ← TenantModel base class
│   ├── permissions.py     ← DRF permission classes
│   └── pagination.py      ← Standard pagination (20 per page)
└── manage.py
```

Key `settings.py` entries:
```python
AUTH_USER_MODEL = 'accounts.User'  # must be set before first migration

MIDDLEWARE = [
    ...
    'rest_framework_simplejwt.middleware.JWTMiddleware',
    'core.middleware.TenantMiddleware',   # after JWT
    ...
]

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_PAGINATION_CLASS': 'core.pagination.StandardPagination',
    'PAGE_SIZE': 20,
}

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=8),   # one work day
    'REFRESH_TOKEN_LIFETIME': timedelta(days=30),
    'ROTATE_REFRESH_TOKENS': True,
}
```

---

## What Good Looks Like — Test Scenarios

After building each step, test these scenarios:

### Tenant isolation test
1. Create Tenant A and Tenant B
2. Log in as Tenant A owner
3. Try GET /api/customers/ → should only see Tenant A's customers
4. Try GET /api/customers/{id_from_tenant_B}/ → should get 404

### Permission test
1. Create a worker with can_create_bill=True, can_view_stock=False
2. Log in as that worker
3. POST /api/bills/ → should succeed
4. GET /api/reports/stock/ → should get 403

### Race condition test
1. Simulate 2 simultaneous POST /api/bills/ for the same product with quantity=5 when only 5 in stock
2. One should succeed, one should fail with stock error
3. Final stock should be 0, not -5

### Bill correction audit test
1. Worker creates a bill
2. Worker submits correction request
3. Log in as owner → approve it
4. Check that both the original and correction are in StockMovement log

---

## Current Models Reference (what I already have)

```python
# Already exists — do not recreate, only extend if needed
class Tenant(models.Model):
    name       = CharField(max_length=200)
    owner      = OneToOneField(User)
    is_active  = BooleanField(default=True)
    created_at = DateTimeField(auto_now_add=True)

class User(AbstractUser):
    tenant = ForeignKey(Tenant, null=True, blank=True)
    role   = CharField(choices=['super_admin','owner','manager','worker'])
    phone  = CharField(max_length=20, blank=True)
```

---

## How to Work With Me

- Always scope queries to the current tenant using `TenantModel` and `TenantManager`
- Always use `@transaction.atomic` + `select_for_update()` for the billing endpoint
- Always use soft deletes (`is_active=False`) — never `instance.delete()`
- Always attach `created_by=request.user` and `tenant=request.user.tenant` when creating records
- When I say "only owner can do X" → use `IsTenantAdmin` permission class
- When I say "worker needs permission" → use `HasWorkerPermission` with the right flag
- Write serializers with nested creates where needed (Bill + BillItems in one request)
- Keep error messages clear and user-friendly — workers may not be technical
- Add docstrings to all views explaining what the endpoint does and who can access it
