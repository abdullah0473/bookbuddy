from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

def current_user():
    uid = session.get("user_id")
    return User.query.get(uid) if uid else None

@auth_bp.get("/register")
def register_get():
    return render_template("auth/register.html", user=current_user(), title="Register")

@auth_bp.post("/register")
def register_post():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    password2 = request.form.get("password2", "")
    role = request.form.get("role", "")

    if not name or not email or not password or not role:
        flash(("error", "All fields are required."))
        return redirect(url_for("auth.register_get"))

    if password != password2:
        flash(("error", "Passwords do not match."))
        return redirect(url_for("auth.register_get"))

    if User.query.filter_by(email=email).first():
        flash(("error", "Email already registered."))
        return redirect(url_for("auth.register_get"))

    user = User(
        name=name,
        email=email,
        role=role,
        password_hash=generate_password_hash(password)
    )
    db.session.add(user)
    db.session.commit()

    session["user_id"] = user.id
    flash(("success", "Account created. You are now logged in."))
    return redirect(url_for("dashboard.dashboard_root"))

@auth_bp.get("/login")
def login_get():
    return render_template("auth/login.html", user=current_user(), title="Login")

@auth_bp.post("/login")
def login_post():
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    user = User.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.password_hash, password):
        flash(("error", "Invalid email or password."))
        return redirect(url_for("auth.login_get"))

    session["user_id"] = user.id
    flash(("success", "Logged in successfully."))
    return redirect(url_for("dashboard.dashboard_root"))

@auth_bp.get("/logout")
def logout():
    session.clear()
    flash(("success", "Logged out."))
    return redirect(url_for("services.home"))
