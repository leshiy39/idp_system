#!/bin/bash

# Имя проекта
PROJECT="devops_ipr"

# Создаём корневую папку
mkdir -p "$PROJECT"
cd "$PROJECT" || exit

# Создаём app и поддиректории
mkdir -p app/templates app/static/js app/static/css app/migrations

# Создаём файлы внутри app
touch app/__init__.py
touch app/models.py
touch app/routes.py
touch app/forms.py

# Шаблоны
touch app/templates/base.html
touch app/templates/login.html
touch app/templates/matrix.html
touch app/templates/tasks.html

# Статические файлы
touch app/static/js/matrix.js
touch app/static/css/styles.css

# Остальные файлы проекта
touch config.py
touch run.py
touch requirements.txt

echo "Дерево файлов для проекта '$PROJECT' успешно создано!"
