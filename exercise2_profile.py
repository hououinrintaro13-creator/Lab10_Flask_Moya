import os
from flask import Flask, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_required, current_user
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///exercise2.db'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
db = SQLAlchemy(app)
login_manager = LoginManager(app)

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(256), nullable=False)
    display_name = db.Column(db.String(100), default='Moya')
    image_filename = db.Column(db.String(200), default='default.png')

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def check_file(filename):
    allowed = ['png', 'jpg', 'jpeg']
    if '.' in filename:
        ext = filename.rsplit('.', 1)[1].lower()
        if ext in allowed:
            return True
    return False

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    user = User.query.get(current_user.id)
    if request.method == 'POST':
        user.display_name = request.form['display_name']
        file = request.files['photo']
        if file and file.filename != '':
            if check_file(file.filename):
                safe_name = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], safe_name))
                user.image_filename = safe_name
            else:
                flash("Only .jpg, .jpeg, and .png files are allowed.")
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
    '''

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        if not User.query.first():
            u = User(email='geofferm@gmail.com', password=generate_password_hash('1234'), display_name='Moya')
            db.session.add(u)
            db.session.commit()
    app.run(debug=True)
