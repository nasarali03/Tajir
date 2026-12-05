"""Load scenario for the Tajir API.

Run (after `manage.py seed_demo --start 3 --tenants 6 ...` and a gunicorn server on :8000):
    .venv/bin/locust -f locustfile.py --headless -u 60 -r 10 -t 90s --host http://127.0.0.1:8000
Exits non-zero if p95 > P95_MS or the failure ratio > MAX_FAIL_RATIO.
"""
import os
import random

from locust import HttpUser, between, events, task

PASSWORD = 'Passw0rd!demo'
TENANTS = [int(x) for x in os.environ.get('TENANTS', '3,4,5,6,7,8').split(',')]
P95_MS = int(os.environ.get('P95_MS', '1500'))
MAX_FAIL_RATIO = float(os.environ.get('MAX_FAIL_RATIO', '0.01'))


class Base(HttpUser):
    abstract = True
    wait_time = between(0.5, 2)

    def login(self, email):
        r = self.client.post('/api/accounts/login/', json={'email': email, 'password': PASSWORD}, name='POST login')
        self.client.headers['Authorization'] = f"Bearer {r.json()['access']}"

    def results(self, path, name, **params):
        with self.client.get(path, params={'page_size': 100, **params}, name=name, catch_response=True) as r:
            if r.status_code != 200:
                r.failure(f'{r.status_code}')
                return []
            return r.json()['results']


class Worker(Base):
    weight = 8

    def on_start(self):
        t = random.choice(TENANTS)
        self.login(f'worker{t}_{random.randint(1, 5)}@demo.test')
        self.customers = [c['id'] for c in self.results('/api/customers/', 'GET customers')]
        self.products = [p['id'] for p in self.results('/api/inventory/products/', 'GET products')]

    @task(6)
    def create_bill(self):
        items = [{'product': random.choice(self.products), 'quantity': random.randint(1, 2), 'unit_type': 'carton'}
                 for _ in range(random.randint(1, 3))]
        with self.client.post('/api/billing/bills/', json={'customer': random.choice(self.customers), 'items': items},
                              name='POST bill', catch_response=True) as r:
            # "Insufficient stock" is a legitimate business answer, not a server fault.
            if r.status_code not in (201, 400):
                r.failure(f'{r.status_code}')

    @task(2)
    def my_bills(self):
        self.results('/api/billing/bills/', 'GET bills')

    @task(2)
    def browse(self):
        self.results('/api/customers/', 'GET customers')
        self.results('/api/inventory/products/', 'GET products')

    @task(1)
    def profile(self):
        self.client.get('/api/accounts/profile/', name='GET profile')


class Owner(Base):
    weight = 2

    def on_start(self):
        self.login(f'owner{random.choice(TENANTS)}@demo.test')

    @task(3)
    def dashboard(self):
        self.client.get('/api/dashboard/tenant-admin/', name='GET tenant dashboard')

    @task(2)
    def reports(self):
        for r in ('dashboard', 'daily', 'monthly', 'stock', 'outstanding'):
            self.client.get(f'/api/reports/reports/{r}/', name='GET report')

    @task(2)
    def lists(self):
        self.results('/api/billing/bills/', 'GET bills')
        self.results('/api/customers/', 'GET customers')
        self.results('/api/inventory/products/', 'GET products')

    @task(1)
    def workers(self):
        self.client.get('/api/accounts/users/', name='GET users')


@events.quitting.add_listener
def _check(environment, **_):
    s = environment.stats.total
    p95 = s.get_response_time_percentile(0.95)
    if s.fail_ratio > MAX_FAIL_RATIO or p95 > P95_MS:
        print(f'LOAD TEST FAILED: fail_ratio={s.fail_ratio:.3%} p95={p95}ms (limits {MAX_FAIL_RATIO:.1%} / {P95_MS}ms)')
        environment.process_exit_code = 1
    else:
        print(f'LOAD TEST PASSED: fail_ratio={s.fail_ratio:.3%} p95={p95}ms')
