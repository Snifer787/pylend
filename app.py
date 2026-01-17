# -*- coding: utf-8 -*-
from flask import Flask, render_template, request, jsonify, redirect, session
import os, subprocess, sys, shutil
from flask_sqlalchemy import SQLAlchemy
import chardet
from urllib.parse import quote_plus
from flask_migrate import Migrate
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "super-secret-key"
password = quote_plus("123")
WORKSPACE = "workspace"
os.makedirs(WORKSPACE, exist_ok=True)

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"postgresql+psycopg2://postgres:{password}@localhost:5432/postgres"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    rules = db.Column(db.String(20), default="user")


migrate = Migrate(app, db)


@app.route("/homelink")
def home():
    user = None
    if "user_id" in session:
        user = User.query.get(session["user_id"])
    return render_template("home.html", user=user)


@app.route('/')
def homelink():
    user = None
    if "user_id" in session:
        user = User.query.get(session["user_id"])
    return render_template("homelink.html", user=user)


@app.route('/profile')
def profile():
    user = None
    if "user_id" in session:
        user = User.query.get(session["user_id"])
    return render_template("profile.html", user=user)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            session["user_id"] = user.id

        return "Login failed"
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form["email"]
        hasdpassword = generate_password_hash(password)

        if User.query.filter_by(email=email).first():
            return "User already exists"

        user = User(email=email, password=hasdpassword)
        db.session.add(user)
        db.session.commit()

        return redirect("/login")
    return render_template("register.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


@app.route("/ide")
def ide():
    if "user_id" not in session:
        return redirect("/login")
    return render_template("index.html")


# 📂 FILE TREE
def build_tree(path):
    tree = []
    for name in os.listdir(path):
        full = os.path.join(path, name)
        if os.path.isdir(full):
            tree.append({
                "type": "folder",
                "name": name,
                "children": build_tree(full)
            })
        else:       
            tree.append({
                "type": "file",
                "name": name
            })
    return tree


@app.route("/tree")
def tree():
    return jsonify(build_tree(WORKSPACE))


@app.route("/open")
def open_file():
    path = os.path.join(WORKSPACE, request.args["path"])

    with open(path, "rb") as f:
        raw = f.read()

    encoding = chardet.detect(raw)["encoding"] or "utf-8"
    return raw.decode(encoding, errors="ignore")


@app.route("/create_file", methods=["POST"])
def create_file():
    data = request.json
    path = os.path.join(WORKSPACE, data["path"], data["name"])
    open(path, "w").close()
    return "", 204


@app.route("/create_folder", methods=["POST"])
def create_folder():
    data = request.json
    os.makedirs(os.path.join(WORKSPACE, data["path"], data["name"]), exist_ok=True)
    return "", 204


@app.route("/delete", methods=["POST"])
def delete():
    path = os.path.join(WORKSPACE, request.json["path"])
    if os.path.isfile(path):
        os.remove(path)
    else:
        shutil.rmtree(path)
    return "", 204


@app.route("/run", methods=["POST"])
def run():
    code = request.json["code"]
    temp = os.path.join(WORKSPACE, "__run__.py")
    with open(temp, "w", encoding="utf-8") as f:
        f.write(code)

    p = subprocess.run(
        [sys.executable, temp],
        capture_output=True,
        text=True
    )
    return jsonify(output=p.stdout + p.stderr)


if __name__ == "__main__":
    app.run(debug=True)
