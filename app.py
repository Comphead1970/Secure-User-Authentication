from flask import Flask, request, redirect, url_for, render_template, flash, session
from models import db, User
from functools import wraps

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key_here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'

db.init_app(app)

# Role-based decorator
def role_required(required_role):
    def wrapper(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'username' not in session:
                flash('Please log in first.')
                return redirect(url_for('login'))
            user = User.query.filter_by(username=session['username']).first()
            if user.role != required_role:
                flash('Access denied: insufficient permissions.')
                return redirect(url_for('dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return wrapper

@app.route('/')
def home():
    return "Hello, Flask with Database!"

# Registration
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if User.query.filter_by(username=username).first():
            flash('Username already exists!')
            return redirect(url_for('register'))

        new_user = User(username=username, role='user')  # default role
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful! You can log in now.')
        return redirect(url_for('login'))

    return render_template('register.html')

# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password!')

        return redirect(url_for('login'))

    return render_template('login.html')

# Dashboard (Protected)
@app.route('/dashboard')
def dashboard():
    if 'username' in session:
        username = session['username']
        user = User.query.filter_by(username=username).first()
        return render_template('dashboard.html', username=username, role=user.role)
    else:
        flash('Please log in first.')
        return redirect(url_for('login'))

# Admin-only Page
@app.route('/admin')
@role_required('admin')
def admin_page():
    return "<h1>Admin Dashboard</h1><p>Only admins can see this page.</p>"

# Logout
@app.route('/logout')
def logout():
    session.pop('username', None)
    flash('Logged out successfully.')
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
