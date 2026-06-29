from django.db import models


# eto moya sobstvennaya model polzovatelya
# ne ispolzuyu standartnuyu AbstractUser chtoby vse bylo svoe
class User(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True, null=True)
    email = models.EmailField(unique=True)
    password_hash = models.CharField(max_length=255)  # hranim hash bcrypt
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # svyaz s rolyu
    role = models.ForeignKey('Role', on_delete=models.SET_NULL, null=True, related_name='users')

    class Meta:
        db_table = 'users'

    def __str__(self):
        return f'{self.last_name} {self.first_name} ({self.email})'


# roli polzovateley v sisteme
class Role(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        db_table = 'roles'

    def __str__(self):
        return self.name


# biznes-elementy - resursy k kotorym ogranichivayem dostup
class BusinessElement(models.Model):
    name = models.CharField(max_length=100, unique=True)  # napr: 'products', 'orders', 'users'
    description = models.TextField(blank=True)

    class Meta:
        db_table = 'business_elements'

    def __str__(self):
        return self.name


# tablica pravil dostupa - serdce sistemy avtorizacii
class AccessRoleRule(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='access_rules')
    element = models.ForeignKey(BusinessElement, on_delete=models.CASCADE, related_name='access_rules')

    # chto mojet delat s chuzhimi obyektami
    read_permission = models.BooleanField(default=False)
    read_all_permission = models.BooleanField(default=False)
    create_permission = models.BooleanField(default=False)
    update_permission = models.BooleanField(default=False)       # svoi
    update_all_permission = models.BooleanField(default=False)   # vse
    delete_permission = models.BooleanField(default=False)       # svoi
    delete_all_permission = models.BooleanField(default=False)   # vse

    class Meta:
        db_table = 'access_role_rules'
        unique_together = ('role', 'element')

    def __str__(self):
        return f'{self.role.name} -> {self.element.name}'
