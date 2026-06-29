# Система аутентификации и авторизации

Бэкенд-приложение на Django REST Framework с собственной системой управления доступом.

---

## Стек

- Python 3.11+
- Django 4.2 + DRF
- PostgreSQL
- bcrypt (хеширование паролей)
- PyJWT (токены)

---

## Запуск

```bash
# Установить зависимости
pip install -r requirements.txt

# Создать БД в postgres
createdb authdb

# Применить миграции
python manage.py makemigrations auth_app
python manage.py migrate

# Загрузить тестовые данные
python seed_data.py

# Запустить сервер
python manage.py runserver
```

---

## Схема БД и система авторизации

### Таблицы

**users** — пользователи системы  
Поля: id, first_name, last_name, middle_name, email, password_hash, is_active, role_id, created_at, updated_at  
Примечание: при "удалении" аккаунта ставится is_active=False, запись в БД остается

**roles** — роли пользователей  
Поля: id, name, description  
Значения: admin, manager, user, guest

**business_elements** — ресурсы приложения, к которым ограничивается доступ  
Поля: id, name, description  
Значения: products, orders, users, access_rules, shops

**access_role_rules** — правила доступа роли к ресурсу  
Поля: id, role_id, element_id + набор флагов прав

### Флаги прав (все Boolean)

| Поле | Значение |
|---|---|
| read_permission | Читать свои объекты |
| read_all_permission | Читать все объекты |
| create_permission | Создавать объекты |
| update_permission | Редактировать свои объекты |
| update_all_permission | Редактировать любые объекты |
| delete_permission | Удалять свои объекты |
| delete_all_permission | Удалять любые объекты |

Идея с _all vs обычным: у каждого объекта есть поле owner_id. Если у роли есть только update_permission (без update_all), то пользователь может менять только те объекты, где owner_id == его id. Если есть update_all_permission — может менять вообще всё.

### Матрица прав (тестовые данные)

| Роль | Ресурс | read | read_all | create | update | update_all | delete | delete_all |
|---|---|---|---|---|---|---|---|---|
| admin | products | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| admin | orders | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| admin | users | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| admin | access_rules | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| manager | products | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ |
| manager | orders | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |
| manager | users | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| manager | access_rules | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| user | products | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| user | orders | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ | ❌ |
| user | users | ✅ | ❌ | ❌ | ✅ | ❌ | ✅ | ❌ |
| guest | products | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| guest | orders | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| guest | users | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |

---

## Аутентификация

Используется JWT (JSON Web Token).

1. Пользователь делает POST /api/auth/login/ с email и паролем
2. Сервер проверяет пароль через bcrypt.checkpw()
3. Если всё ок — генерируется JWT токен с user_id внутри, срок 24 часа
4. Клиент сохраняет токен и шлет его в каждом запросе: `Authorization: Bearer <token>`
5. Мой middleware (JWTAuthMiddleware) перехватывает каждый запрос, расшифровывает токен и кладет объект пользователя в request.current_user
6. При logout токен удаляется на стороне клиента (серверный blacklist не реализован, но можно добавить через Redis)

---

## API

### Аутентификация

```
POST /api/auth/register/        Регистрация
POST /api/auth/login/           Вход (получить токен)
POST /api/auth/logout/          Выход
GET  /api/auth/profile/         Просмотр профиля
PATCH /api/auth/profile/        Обновление профиля
DELETE /api/auth/profile/       Удаление аккаунта (мягкое)
GET  /api/auth/users/           Список пользователей (только admin)
GET  /api/auth/access-rules/    Правила доступа (только admin)
PATCH /api/auth/access-rules/<id>/  Изменить правило (только admin)
```

### Бизнес-объекты (mock)

```
GET    /api/products/       Список товаров
POST   /api/products/       Создать товар
GET    /api/products/<id>/  Конкретный товар
PATCH  /api/products/<id>/  Изменить товар
DELETE /api/products/<id>/  Удалить товар
GET    /api/orders/         Список заказов
POST   /api/orders/         Создать заказ
GET    /api/shops/          Список магазинов
```

---

## Тестовые пользователи

| Email | Пароль | Роль |
|---|---|---|
| admin@test.com | admin123 | admin |
| manager@test.com | manager123 | manager |
| user@test.com | user123 | user |
| guest@test.com | guest123 | guest |

---

## Примеры запросов

```bash
# Регистрация
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"first_name":"Test","last_name":"Testov","email":"t@t.com","password":"pass123","password_confirm":"pass123"}'

# Логин
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@test.com","password":"admin123"}'

# Запрос с токеном
curl http://localhost:8000/api/products/ \
  -H "Authorization: Bearer <ваш_токен>"
```
