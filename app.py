from flask import Flask, render_template_string, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3

app = Flask(__name__)
app.secret_key = "securekey123"

# =========================
# DATABASE SETUP
# =========================

conn = sqlite3.connect('users.db')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
''')

conn.commit()
conn.close()

# =========================
# HTML TEMPLATE
# =========================

html = '''

<!DOCTYPE html>
<html>
<head>
    <title>Secure Login System</title>

    <style>

        body{
            font-family: Arial;
            background:#f2f2f2;
            text-align:center;
            margin-top:50px;
        }

        .container{
            background:white;
            width:350px;
            margin:auto;
            padding:30px;
            border-radius:10px;
            box-shadow:0px 0px 10px gray;
        }

        input{
            width:90%;
            padding:10px;
            margin:10px;
        }

        button{
            padding:10px 20px;
            background:blue;
            color:white;
            border:none;
            border-radius:5px;
            cursor:pointer;
        }

        a{
            text-decoration:none;
        }

    </style>

</head>

<body>

<div class="container">

<h2>Secure Login System</h2>

<form method="POST">

<input type="text" name="username" placeholder="Enter Username" required>

<input type="password" name="password" placeholder="Enter Password" required>

<button type="submit">{{ button }}</button>

</form>

<br>

<a href="/register">Register</a> |
<a href="/login">Login</a> |
<a href="/dashboard">Dashboard</a> |
<a href="/logout">Logout</a>

<p>{{ message }}</p>

</div>

</body>
</html>

'''

# =========================
# HOME
# =========================

@app.route('/')
def home():
    return redirect('/login')

# =========================
# REGISTER
# =========================

@app.route('/register', methods=['GET', 'POST'])
def register():

    message = ""

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        # HASH PASSWORD
        hashed_password = generate_password_hash(password)

        try:

            conn = sqlite3.connect('users.db')
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO users(username,password) VALUES (?,?)",
                (username, hashed_password)
            )

            conn.commit()
            conn.close()

            message = "Registration Successful"

        except:
            message = "Username already exists"

    return render_template_string(
        html,
        button="Register",
        message=message
    )

# =========================
# LOGIN
# =========================

@app.route('/login', methods=['GET', 'POST'])
def login():

    message = ""

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=?",
            (username,)
        )

        user = cursor.fetchone()

        conn.close()

        if user and check_password_hash(user[2], password):

            session['user'] = username
            return redirect('/dashboard')

        else:
            message = "Invalid Username or Password"

    return render_template_string(
        html,
        button="Login",
        message=message
    )

# =========================
# DASHBOARD
# =========================

@app.route('/dashboard')
def dashboard():

    if 'user' in session:

        return f"""

        <h1>Welcome {session['user']}</h1>

        <a href='/logout'>Logout</a>

        """

    return redirect('/login')

# =========================
# LOGOUT
# =========================

@app.route('/logout')
def logout():

    session.pop('user', None)

    return redirect('/login')

# =========================
# RUN APP
# =========================

if __name__ == '__main__':
    app.run(debug=True)