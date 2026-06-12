# Task Manager API

Простий REST API для управління задачами з авторизацією користувачів через JWT.

Проєкт створений для практики backend-розробки, роботи з базами даних та побудови захищеного API.

---

## 🚀 Мета проєкту

- Навчитись будувати REST API
- Реалізувати систему автентифікації (JWT)
- Попрактикувати роботу з базою даних
- Реалізувати CRUD операції
- Закріпити структуру backend-проєкту

---

## 🧰 Технології

- Python (FastAPI)
- SQLite (база даних)
- SQLAlchemy (ORM)
- Pydantic (валідація даних)
- JWT (авторизація)
- Docker (контейнеризація)

---

## 📌 Функціонал

### 👤 Користувачі
- Реєстрація користувача
- Логін користувача
- Отримання JWT токена
- Захищені ендпоінти

---

### 📋 Задачі (Tasks)
- Створення задачі (title, description, category)
- Отримання списку задач користувача
- Фільтрація за статусом (pending / completed)
- Фільтрація за категорією
- Отримання задачі по ID
- Оновлення задачі
- Видалення задачі

---

## 🔐 Авторизація

Всі захищені ендпоінти працюють через JWT токен.

Хешування паролів - бібліотека passlib

---

## 🗄️ Структура бази даних (план)

### User
- id
- username
- email
- password_hash
- created_at

### Task
- id
- title
- description
- category
- status (pending / completed)
- user_id (foreign key)
- created_at

---

## 📁 API Endpoints (план)

### Auth
- POST /auth/register
- POST /auth/login

### Tasks
- GET /tasks
- GET /tasks/{id}
- POST /tasks
- PUT /tasks/{id}
- DELETE /tasks/{id}

---

## ⚙️ Запуск проєкту без докера

```bash
git clone https://github.com/Deniska4308/Task_Manager_API.git
cd Task_Manager_API.git

python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

pip install -r requirements.txt

uvicorn app.main:app --reload
```