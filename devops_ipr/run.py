import csv
from app import create_app, db
from app.models import User, Competency
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    db.create_all()

    # Создаём админа и тестового пользователя
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', password_hash=generate_password_hash('admin123'), role='admin')
        db.session.add(admin)
        print("Создан админ: admin / admin123")

    if not User.query.filter_by(username='user1').first():
        user = User(username='user1', password_hash=generate_password_hash('user123'), role='user')
        db.session.add(user)
        print("Создан тестовый пользователь: user1 / user123")

    db.session.commit()

    # Импорт компетенций из CSV при первом запуске
    if not Competency.query.first():
        with open('default_matrix.csv', newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                Competency.create(
                    group=row['group'],
                    subcompetency=row['subcompetency'],
                    level=row['level'],
                    description=row.get('description',''),
                    question=row.get('question','')
                )
        print("Матрица компетенций импортирована из CSV")

if __name__ == "__main__":
    app.run(debug=True, port=5010, host="0.0.0.0")
