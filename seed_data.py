"""
Zapolnyaem BD testovymi danymi:
- roli: admin, manager, user, guest
- biznes-elementy: products, orders, users, access_rules
- pravila dostupa dlya kazhdoy roli

Zapuskat posle makemigrations i migrate:
    python manage.py migrate
    python manage.py shell < seed_data.py
"""
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'auth_project.settings')
django.setup()

from auth_app.models import Role, BusinessElement, AccessRoleRule
from auth_app.utils import hash_password


# --- ROLI ---
roles_data = [
    {'name': 'admin', 'description': 'Polnyy dostup ko vsemu'},
    {'name': 'manager', 'description': 'Mozhet upravlyat tovarami i zakazami'},
    {'name': 'user', 'description': 'Obychnyy polzovatel'},
    {'name': 'guest', 'description': 'Tolko chtenie'},
]

roles = {}
for r in roles_data:
    obj, created = Role.objects.get_or_create(name=r['name'], defaults={'description': r['description']})
    roles[r['name']] = obj
    print(f"{'Sozdana' if created else 'Uzhe est'} rol: {r['name']}")


# --- BIZNES-ELEMENTY (resursy) ---
elements_data = [
    {'name': 'products', 'description': 'Tovary v magazine'},
    {'name': 'orders', 'description': 'Zakazy polzovateley'},
    {'name': 'users', 'description': 'Uchetnye zapisi polzovateley'},
    {'name': 'access_rules', 'description': 'Pravila dostupa (eta tablica)'},
    {'name': 'shops', 'description': 'Magaziny'},
]

elements = {}
for e in elements_data:
    obj, created = BusinessElement.objects.get_or_create(name=e['name'], defaults={'description': e['description']})
    elements[e['name']] = obj
    print(f"{'Sozdan' if created else 'Uzhe est'} element: {e['name']}")


# --- PRAVILA DOSTUPA ---
# format: (rol, element, read, read_all, create, update, update_all, delete, delete_all)
rules = [
    # ADMIN - vsё mozhet
    ('admin', 'products',     True, True, True, True, True, True, True),
    ('admin', 'orders',       True, True, True, True, True, True, True),
    ('admin', 'users',        True, True, True, True, True, True, True),
    ('admin', 'access_rules', True, True, True, True, True, True, True),
    ('admin', 'shops',        True, True, True, True, True, True, True),

    # MANAGER - upravlyaet tovarami i zakazami, no ne polzovatelyami
    ('manager', 'products', True, True, True, True, True, False, False),
    ('manager', 'orders',   True, True, True, True, True, True,  False),
    ('manager', 'users',    True, True, False, False, False, False, False),
    ('manager', 'shops',    True, True, True, True, True, False, False),
    ('manager', 'access_rules', False, False, False, False, False, False, False),

    # USER - chitaet vse, menяet tol'ko svoe
    ('user', 'products', True,  True,  False, False, False, False, False),
    ('user', 'orders',   True,  False, True,  True,  False, True,  False),  # svoi zakazy
    ('user', 'users',    True,  False, False, True,  False, True,  False),  # svoy profil
    ('user', 'shops',    True,  True,  False, False, False, False, False),
    ('user', 'access_rules', False, False, False, False, False, False, False),

    # GUEST - tolko chtenie publichnyh dannyh
    ('guest', 'products', True,  True,  False, False, False, False, False),
    ('guest', 'orders',   False, False, False, False, False, False, False),
    ('guest', 'users',    False, False, False, False, False, False, False),
    ('guest', 'shops',    True,  True,  False, False, False, False, False),
    ('guest', 'access_rules', False, False, False, False, False, False, False),
]

for role_name, elem_name, r, ra, c, u, ua, d, da in rules:
    obj, created = AccessRoleRule.objects.update_or_create(
        role=roles[role_name],
        element=elements[elem_name],
        defaults={
            'read_permission': r,
            'read_all_permission': ra,
            'create_permission': c,
            'update_permission': u,
            'update_all_permission': ua,
            'delete_permission': d,
            'delete_all_permission': da,
        }
    )
    print(f"{'Sozdano' if created else 'Obnovleno'} pravilo: {role_name} -> {elem_name}")


# --- TESTOVYE POLZOVATELI ---
from auth_app.models import User

test_users = [
    {
        'first_name': 'Ivan',
        'last_name': 'Petrov',
        'middle_name': 'Sergeevich',
        'email': 'admin@test.com',
        'password': 'admin123',
        'role': 'admin',
    },
    {
        'first_name': 'Maria',
        'last_name': 'Sidorova',
        'middle_name': '',
        'email': 'manager@test.com',
        'password': 'manager123',
        'role': 'manager',
    },
    {
        'first_name': 'Aleksey',
        'last_name': 'Ivanov',
        'middle_name': 'Nikolaevich',
        'email': 'user@test.com',
        'password': 'user123',
        'role': 'user',
    },
    {
        'first_name': 'Gost',
        'last_name': 'Bezymyanny',
        'middle_name': '',
        'email': 'guest@test.com',
        'password': 'guest123',
        'role': 'guest',
    },
]

for u_data in test_users:
    if not User.objects.filter(email=u_data['email']).exists():
        User.objects.create(
            first_name=u_data['first_name'],
            last_name=u_data['last_name'],
            middle_name=u_data['middle_name'],
            email=u_data['email'],
            password_hash=hash_password(u_data['password']),
            role=roles[u_data['role']],
        )
        print(f"Sozdan polzovatel: {u_data['email']} (rol: {u_data['role']})")
    else:
        print(f"Polzovatel uzhe sushchestvuet: {u_data['email']}")

print("\nGotovo! Testovye dannye zagruzheny.")
