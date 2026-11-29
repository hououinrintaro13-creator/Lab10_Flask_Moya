from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///exercise1.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='viewer')

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash("Login successful!")
            return redirect(url_for('students'))
        else:
            flash("Wrong email or password.")
    return '''
    <h2>Login</h2>
    <form method="POST">
        Email: <input type="email" name="email" required><br>
        Password: <input type="password" name="password" required><br>
        <button type="submit">Login</button>
    </form>
    '''

@app.route('/students')
@login_required
def students():
    all_students = Student.query.all()
    html = f"<h2>Students List (Role: {current_user.role})</h2>"
    if current_user.role == 'admin':
        html += '''
        <form method="POST" action="/add">
            <input type="text" name="name" placeholder="Full Name" required>
            <input type="email" name="email" placeholder="Email" required>
            <button type="submit">Add Student</button>
        </form>
        '''
    html += "<ul>"
    for s in all_students:
        html += f"<li>{s.full_name} ({s.email})"
        if current_user.role == 'admin':
            html += f" <a href='/delete/{s.id}'>Delete</a>"
        html += "</li>"
    html += "</ul><a href='/logout'>Logout</a>"
    return html

@app.route('/add', methods=['POST'])
@login_required
def add():
    if current_user.role == 'admin':
        new_student = Student(full_name=request.form['name'], email=request.form['email'])
        db.session.add(new_student)
        db.session.commit()
    else:
        flash("Only admin can add students.")
    return redirect(url_for('students'))

@app.route('/delete/<int:id>')
@login_required
def delete(id):
    if current_user.role == 'admin':
        student = Student.query.get_or_404(id)
        db.session.delete(student)
        db.session.commit()
    else:
        flash("Only admin can delete students.")
    return redirect(url_for('students'))

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(email='admin@tup.edu.ph').first():
            admin = User(email='admin@tup.edu.ph', password=generate_password_hash('1234'), role='admin')
            viewer = User(email='viewer@tup.edu.ph', password=generate_password_hash('1234'), role='viewer')
            db.session.add(admin)
            db.session.add(viewer)
            db.session.commit()
    app.run(debug=True)
