import os
from flask import Flask, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///exercise2.db'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(256), nullable=False)
    display_name = db.Column(db.String(100), default='Moya')
    image_filename = db.Column(db.String(200), default='default.png')

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def check_file(file):
    allowed_ext = ['png', 'jpg', 'jpeg']
    allowed_mime = ['image/png', 'image/jpeg']
    if '.' in file.filename:
        ext = file.filename.rsplit('.', 1)[1].lower()
        if ext in allowed_ext and file.mimetype in allowed_mime:
            return True
    return False

@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form['email']).first()
        if user and check_password_hash(user.password, request.form['password']):
            login_user(user)
            return redirect(url_for('profile'))
        flash("Wrong email or password.")
    return '''
    <h2>Login to Profile</h2>
    <form method="POST">
        Email: <input type="email" name="email" value="geofferm@gmail.com" required><br>
        Password: <input type="password" name="password" value="1234" required><br>
        <button type="submit">Login</button>
    </form>
    '''

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    user = User.query.get(current_user.id)
    if request.method == 'POST':
        user.display_name = request.form['display_name']
        file = request.files['photo']
        if file and file.filename != '':
            if check_file(file):
                safe_name = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], safe_name))
                user.image_filename = safe_name
            else:
                flash("Only .jpg, .jpeg, and .png image files are allowed.")
                return redirect(url_for('profile'))
        db.session.commit()
        flash("Profile updated!")
        return redirect(url_for('profile'))

    return f'''
    <h2>My Profile</h2>
    <img src="/static/uploads/{user.image_filename}" width="100"><br>
    <p>Name: {user.display_name}</p>
    <form method="POST" enctype="multipart/form-data">
        New Name: <input type="text" name="display_name" value="{user.display_name}" required><br>
        Upload Photo: <input type="file" name="photo"><br>
        <button type="submit">Save</button>
    </form>
    <br><a href="/logout">Logout</a>
    '''

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        if not User.query.first():
            u = User(email='geofferm@gmail.com', password=generate_password_hash('1234'), display_name='Moya')
            db.session.add(u)
            db.session.commit()
    app.run(debug=True)
