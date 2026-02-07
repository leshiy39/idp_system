# Архитектура приложения

## 1️⃣ Стек технологий

* **Backend:** Flask, Flask-Login, Flask-Migrate, Flask-SQLAlchemy
* **Frontend:** Bootstrap 5, JS (для модальных окон, интерактивных таблиц)
* **База данных:** SQLite (для прототипа) или PostgreSQL
* **Аутентификация:** Пользователи + роли (admin, user)
* **Разделение фронта:** Jinja2-шаблоны + отдельные JS для интерактивности

---

## 2️⃣ Модели данных (SQLAlchemy)

```python
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()

# Пользователь
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(10), default='user')  # 'user' или 'admin'
    competencies = db.relationship('UserCompetency', backref='user', lazy=True)
    tasks = db.relationship('DevelopmentTask', backref='user', lazy=True)

# Компетенция
class Competency(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    group = db.Column(db.String(50))
    subcompetency = db.Column(db.String(100))
    level = db.Column(db.String(10))  # L1, L2, L3, L4
    description = db.Column(db.Text)
    question = db.Column(db.Text)  # только для админа

# Связь пользователь-компетенция (отметка уровня)
class UserCompetency(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    competency_id = db.Column(db.Integer, db.ForeignKey('competency.id'))
    achieved = db.Column(db.Boolean, default=False)

# Задачи для перехода на следующий уровень
class DevelopmentTask(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    competency_id = db.Column(db.Integer, db.ForeignKey('competency.id'))
    request_text = db.Column(db.Text)
    admin_response = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')  # pending, answered
```

---

## 3️⃣ Маршруты Flask (Backend)

### Авторизация

* `/login` — форма входа
* `/logout` — выход
* `/register` — только для админа создание пользователей (можно отключить для публичной версии)

### Матрица компетенций

* `/matrix` — просмотр матрицы (пользователь видит свои отмеченные компетенции; админ видит с вопросами)
* `/competency/mark/<id>` — AJAX-запрос для отметки компетенции (user)
* `/competency/unmark/<id>` — снять отметку

### Задачи на рост

* `/task/request/<competency_id>` — пользователь отправляет запрос (модальное окно)
* `/task/respond/<task_id>` — админ отвечает на запрос (текстовое поле)
* `/tasks` — админ видит все запросы пользователей

### Пользователи и роли

* Роли проверяются через декоратор `@admin_required`
* Доступ к функционалу зависит от роли

---

## 4️⃣ Frontend (Bootstrap + JS)

### Страница матрицы

* **Таблица**: группы, подкомпетенции, L1–L4 (цветовая схема, как в Confluence)
* **Для пользователя:**

  * Чекбоксы возле каждой компетенции → отметить/снять
  * Кнопка «Запросить задачу» → открывает модальное окно Bootstrap
* **Для админа:**

  * Таблица с вопросами (компетенция + вопросы + отметки пользователей)
  * Возможность фильтровать пользователей и видеть их отметки

### Модальное окно Bootstrap для запроса задачи

```html
<!-- Пользователь -->
<div class="modal fade" id="taskModal" tabindex="-1">
  <div class="modal-dialog">
    <div class="modal-content">
      <form id="taskForm">
        <div class="modal-header">
          <h5 class="modal-title">Запросить задачу для перехода</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <textarea name="request_text" class="form-control" placeholder="Опишите задачу" required></textarea>
        </div>
        <div class="modal-footer">
          <button type="submit" class="btn btn-primary">Отправить</button>
        </div>
      </form>
    </div>
  </div>
</div>
```

### Админская форма ответа

```html
<div class="modal fade" id="respondModal" tabindex="-1">
  <div class="modal-dialog">
    <div class="modal-content">
      <form id="respondForm">
        <div class="modal-header">
          <h5 class="modal-title">Ответ на запрос</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <textarea name="admin_response" class="form-control" required></textarea>
        </div>
        <div class="modal-footer">
          <button type="submit" class="btn btn-success">Ответить</button>
        </div>
      </form>
    </div>
  </div>
</div>
```

---

## 5️⃣ JS для интерактивности

* Отметка компетенции → AJAX-запрос к `/competency/mark/<id>`
* Запрос задачи → AJAX POST `/task/request/<competency_id>`
* Ответ админа → AJAX POST `/task/respond/<task_id>`
* Обновление таблицы без перезагрузки страницы

---

## 6️⃣ Пример структуры проекта

```
devops_ipr/
│
├─ app/
│   ├─ __init__.py
│   ├─ models.py
│   ├─ routes.py
│   ├─ forms.py
│   ├─ templates/
│   │   ├─ base.html
│   │   ├─ login.html
│   │   ├─ matrix.html
│   │   ├─ tasks.html
│   └─ static/
│       ├─ js/
│       │   └─ matrix.js
│       └─ css/
│           └─ styles.css
│
├─ migrations/
├─ config.py
├─ run.py
└─ requirements.txt
```

---

## 7️⃣ Особенности

1. **Матрица разделена по уровням** (L1 → L2 → L3 → L4)
2. **Пользователь видит только свои отметки**, админ — всю матрицу с вопросами
3. **Запрос задач** → текстовое поле, модальное окно
4. **Админ отвечает на задачи**, статус меняется на `answered`
5. Можно легко добавить **уведомления на email или интеграцию с Slack** для оповещений
