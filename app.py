from flask import *
from werkzeug.security import check_password_hash, generate_password_hash
import db
from markupsafe import escape

app = Flask(__name__)
app.secret_key = "IJUSTHITTHEJACKPOT67"
app.config.database = "database/flaskr.sqlite"

def create_app():
    db.init_app(app)


def login(username, password):
    data = db.get_db()
    error = None
    user = data.execute(
        'SELECT * FROM user WHERE username = ?', (username,)
    ).fetchone()

    if user is None:
        error = 'Incorrect username.'
    elif not check_password_hash(user['password'], password):
        error = 'Incorrect password.'

    if error is None:
        session.clear()
        session['user_id'] = user['id']

    return error


def register(username, password):
    data = db.get_db()
    error = None

    if not username:
        error = 'Username is required.'
    elif not password:
        error = 'Password is required.'

    if error is None:
        try:
            data.execute(
                "INSERT INTO user (username, password, note) VALUES (?, ?, ?)",
                (username, generate_password_hash(password), ""),
            )
            data.commit()
        except data.IntegrityError:
            error = f"User {username} is already registered."

    return error


@app.route("/")
def does_any_function_name_work():
    return render_template("index.html")


@app.route("/login", methods=("GET", "POST"))
def login_request():
    if request.method == "POST":
        error = login(request.form["name"], request.form["password"])
        if error:
            flash(error)
        else:
            return redirect("/home")

    return render_template("login.html")


@app.route("/login/newuser", methods=("GET", "POST"))
def register_request():
    if request.method == "POST":
        error = register(request.form["name"], request.form["password"])
        if error:
            flash(error)
        else:
            error = login(request.form["name"], request.form["password"])
            if error:
                flash(error)
            else:
                return redirect("/home")

    return render_template("login.html")


@app.route("/home", methods=("GET", "POST"))
def open_home():
    if request.method == "GET":
        if session and "user_id" in session:
            return render_template("home.html")
    else:
        if session and "user_id" in session:
            data = db.get_db()

            try:
                data.execute(
                    'SELECT (note) FROM user WHERE id = ?', (session["user_id"])
                ).fetchone()
            except data.OperationalError:
                data.execute("ALTER TABLE user ADD note TEXT NOT NULL")
                data.commit()

            data.execute("UPDATE user SET (note) = (?) WHERE id = (?)",
                                (request.form["note"], session["user_id"]),
                        )
            data.commit()

            return render_template("home.html")

    return redirect("/login")
                        

@app.context_processor
def set_user_data():
    username = "Not logged in"
    id = None

    if session and "user_id" in session:
        data = db.get_db()
        user = data.execute(
            'SELECT * FROM user WHERE id = ?', (session["user_id"],)
        ).fetchone()

        username = user["username"]
        id = session["user_id"]

    return dict(username = username, id = id)
