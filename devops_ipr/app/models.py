from . import db
from flask_login import UserMixin
from datetime import datetime


# -------------------
# Пользователи
# -------------------
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(10), default='user')  # user | admin

    # связи
    competencies = db.relationship(
        'UserCompetency',
        backref='user',
        lazy=True,
        cascade='all, delete-orphan'
    )

    tasks = db.relationship(
        'DevelopmentTask',
        backref='user',
        lazy=True,
        cascade='all, delete-orphan'
    )

    admin_logs = db.relationship(
        'AuditLog',
        backref='admin',
        lazy=True
    )

    def __repr__(self):
        return f'<User {self.username}>'


# -------------------
# Компетенции
# -------------------
class Competency(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    group = db.Column(db.String(50), nullable=False)
    subcompetency = db.Column(db.String(100), nullable=False)
    level = db.Column(db.String(10), nullable=False)  # L1, L2, L3, L4
    description = db.Column(db.Text)
    question = db.Column(db.Text)  # видно только админу

    user_competencies = db.relationship(
        'UserCompetency',
        backref='competency',
        lazy=True,
        cascade='all, delete-orphan'
    )

    tasks = db.relationship(
        'DevelopmentTask',
        backref='competency',
        lazy=True,
        cascade='all, delete-orphan'
    )

    # -------------------
    # CRUD
    # -------------------
    @staticmethod
    def create(group, subcompetency, level, description='', question=''):
        c = Competency(
            group=group,
            subcompetency=subcompetency,
            level=level,
            description=description,
            question=question
        )
        db.session.add(c)
        db.session.commit()
        return c

    def update(self, group=None, subcompetency=None, level=None, description=None, question=None):
        if group is not None:
            self.group = group
        if subcompetency is not None:
            self.subcompetency = subcompetency
        if level is not None:
            self.level = level
        if description is not None:
            self.description = description
        if question is not None:
            self.question = question

        db.session.commit()

    def delete(self):
        db.session.delete(self)
        db.session.commit()

    def __repr__(self):
        return f'<Competency {self.group}/{self.subcompetency}/{self.level}>'


# -------------------
# Связь пользователь-компетенция
# -------------------
class UserCompetency(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    competency_id = db.Column(db.Integer, db.ForeignKey('competency.id'), nullable=False)
    achieved = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f'<UserCompetency user={self.user_id} comp={self.competency_id}>'


# -------------------
# Задачи развития
# -------------------
class DevelopmentTask(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    competency_id = db.Column(db.Integer, db.ForeignKey('competency.id'), nullable=False)

    request_text = db.Column(db.Text, nullable=False)
    admin_response = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')  # pending | answered
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Task {self.id} status={self.status}>'


# -------------------
# Аудит действий администратора
# -------------------
class AuditLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    admin_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=False
    )

    action = db.Column(db.String(100), nullable=False)
    target = db.Column(db.String(255))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Audit {self.action} by {self.admin_id}>'
