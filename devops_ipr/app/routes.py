from flask import Blueprint, render_template, redirect, url_for, request, flash, jsonify, abort
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

from .models import (
    db,
    User,
    Competency,
    UserCompetency,
    DevelopmentTask,
    AuditLog
)

main = Blueprint('main', __name__)

# =====================================================
# Декоратор для админа
# =====================================================
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


# =====================================================
# Аудит действий администратора
# =====================================================
def log_admin_action(action, target):
    log = AuditLog(
        admin_id=current_user.id,
        action=action,
        target=target
    )
    db.session.add(log)
    db.session.commit()


# =====================================================
# Авторизация
# =====================================================
@main.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('main.matrix'))

        flash('Неправильные логин или пароль')

    return render_template('login.html')


@main.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.login'))


# =====================================================
# Главная / матрица
# =====================================================
@main.route('/')
@login_required
def index():
    return redirect(url_for('main.matrix'))


@main.route('/matrix')
@login_required
def matrix():
    competencies = Competency.query.order_by(
        Competency.group,
        Competency.subcompetency,
        Competency.level
    ).all()

    # Отметки компетенций пользователя
    user_marks = {
        uc.competency_id: uc.achieved
        for uc in current_user.competencies
    }

    # Словарь для запросов задач: если есть ответ админа, показываем его, иначе "Запрос отправлен"
    user_tasks = {
        t.competency_id: t.admin_response or "Запрос отправлен"
        for t in current_user.tasks
        if t.status != "pending"  # показываем только те, которые уже обработаны
    }

    return render_template(
        'matrix.html',
        competencies=competencies,
        user_marks=user_marks,
        user_tasks=user_tasks,      # передаём в шаблон
        is_admin=current_user.role == 'admin'
    )



# =====================================================
# Отметка компетенций пользователем
# =====================================================
@main.route('/competency/mark/<int:id>', methods=['POST'])
@login_required
def mark_competency(id):
    uc = UserCompetency.query.filter_by(
        user_id=current_user.id,
        competency_id=id
    ).first()

    if not uc:
        uc = UserCompetency(
            user_id=current_user.id,
            competency_id=id,
            achieved=True
        )
        db.session.add(uc)
    else:
        uc.achieved = True

    db.session.commit()
    return jsonify(success=True)


@main.route('/competency/unmark/<int:id>', methods=['POST'])
@login_required
def unmark_competency(id):
    uc = UserCompetency.query.filter_by(
        user_id=current_user.id,
        competency_id=id
    ).first()

    if uc:
        uc.achieved = False
        db.session.commit()

    return jsonify(success=True)


# =====================================================
# CRUD компетенций (админ)
# =====================================================
@main.route('/competency/create', methods=['POST'])
@login_required
@admin_required
def create_competency():
    data = request.form

    c = Competency.create(
        group=data.get('group'),
        subcompetency=data.get('subcompetency'),
        level=data.get('level'),
        description=data.get('description', ''),
        question=data.get('question', '')
    )

    log_admin_action('create_competency', f'{c.group}/{c.subcompetency}/{c.level}')
    return jsonify(success=True, id=c.id)


@main.route('/competency/edit/<int:id>', methods=['POST'])
@login_required
@admin_required
def edit_competency(id):
    c = Competency.query.get_or_404(id)
    data = request.form

    c.update(
        group=data.get('group'),
        subcompetency=data.get('subcompetency'),
        level=data.get('level'),
        description=data.get('description'),
        question=data.get('question')
    )

    log_admin_action('edit_competency', f'{c.group}/{c.subcompetency}/{c.level}')
    return jsonify(success=True)


@main.route('/competency/delete/<int:id>', methods=['POST'])
@login_required
@admin_required
def delete_competency(id):
    c = Competency.query.get_or_404(id)
    name = f'{c.group}/{c.subcompetency}/{c.level}'

    c.delete()
    log_admin_action('delete_competency', name)

    return jsonify(success=True)


# =====================================================
# Задачи развития
# =====================================================
@main.route('/task/request/<int:competency_id>', methods=['POST'])
@login_required
def request_task(competency_id):
    # Пользователь отправляет только комментарий
    comment = request.form.get('request_text', '').strip()

    task = DevelopmentTask(
        user_id=current_user.id,
        competency_id=competency_id,
        request_text=comment,
        status='pending'  # статус pending пока админ не ответил
    )

    db.session.add(task)
    db.session.commit()

    return jsonify(success=True)



@main.route('/tasks')
@login_required
@admin_required
def tasks():
    tasks = DevelopmentTask.query.order_by(DevelopmentTask.status).all()
    return render_template('tasks.html', tasks=tasks)


@main.route('/task/respond/<int:task_id>', methods=['POST'])
@login_required
@admin_required
def respond_task(task_id):
    task = DevelopmentTask.query.get_or_404(task_id)
    response_text = request.form.get('admin_response', '').strip()

    if not response_text:
        return jsonify(success=False, error='Ответ не может быть пустым')

    task.admin_response = response_text
    task.status = 'assigned'  # изменяем статус на назначено

    db.session.commit()
    log_admin_action('respond_task', f'task_id={task.id}')

    return jsonify(success=True)



# =====================================================
# Управление пользователями (админ)
# =====================================================
@main.route('/admin/users')
@login_required
@admin_required
def admin_users():
    users = User.query.all()
    return render_template('users.html', users=users)


@main.route('/admin/users/create', methods=['POST'])
@login_required
@admin_required
def create_user():
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '')
    role = request.form.get('role', 'user')

    if not username or not password:
        return jsonify(success=False, error='Логин и пароль обязательны')

    if len(password) < 6:
        return jsonify(success=False, error='Пароль минимум 6 символов')

    if User.query.filter_by(username=username).first():
        return jsonify(success=False, error='Пользователь уже существует')

    user = User(
        username=username,
        password_hash=generate_password_hash(password),
        role=role
    )

    db.session.add(user)
    db.session.commit()

    log_admin_action('create_user', username)
    return jsonify(success=True)


@main.route('/admin/users/edit/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def edit_user(user_id):
    user = User.query.get_or_404(user_id)

    username = request.form.get('username', '').strip()
    role = request.form.get('role', 'user')
    password = request.form.get('password')

    if not username:
        return jsonify(success=False, error='Логин не может быть пустым')

    if password and len(password) < 6:
        return jsonify(success=False, error='Пароль минимум 6 символов')

    user.username = username
    user.role = role

    if password:
        user.password_hash = generate_password_hash(password)

    db.session.commit()
    log_admin_action('edit_user', username)

    return jsonify(success=True)


@main.route('/admin/users/delete/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    if user_id == current_user.id:
        return jsonify(success=False, error='Нельзя удалить самого себя')

    user = User.query.get_or_404(user_id)

    if user.username == 'admin':
        return jsonify(success=False, error='Нельзя удалить системного администратора')

    db.session.delete(user)
    db.session.commit()

    log_admin_action('delete_user', user.username)
    return jsonify(success=True)


@main.route('/admin/users/<int:user_id>/matrix')
@login_required
@admin_required
def view_user_matrix(user_id):
    user = User.query.get_or_404(user_id)
    competencies = Competency.query.order_by(Competency.group, Competency.subcompetency, Competency.level).all()
    user_marks = {uc.competency_id: uc.achieved for uc in user.competencies}
    return render_template(
        'matrix.html',
        competencies=competencies,
        user_marks=user_marks,
        is_admin=True,      # чтобы показать администратору все кнопки
        view_only=True,     # добавим флаг "только просмотр"
        viewed_user=user     # для заголовка или подсказки
    )


@main.route('/task/delete/<int:task_id>', methods=['POST'])
@login_required
@admin_required
def delete_task(task_id):
    task = DevelopmentTask.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    log_admin_action('delete_task', f'task_id={task.id}')
    return jsonify(success=True)
