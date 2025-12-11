import os
from datetime import datetime, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from werkzeug.utils import secure_filename
from models import db, User, Service, Review, Booking

services_bp = Blueprint("services", __name__)

def current_user():
    uid = session.get("user_id")
    return User.query.get(uid) if uid else None

def login_required():
    user = current_user()
    if not user:
        flash(("error", "Please login first."))
        return None
    return user

def allowed_image(filename):
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in current_app.config["ALLOWED_IMAGE_EXTENSIONS"]

@services_bp.get("/")
def home():
    top_services = Service.query.filter_by(is_active=True).order_by(Service.created_at.desc()).limit(3).all()
    return render_template("index.html", top_services=top_services, user=current_user(), active="home")

@services_bp.get("/explore")
def explore():
    services = Service.query.filter_by(is_active=True).order_by(Service.created_at.desc()).all()
    return render_template("services/services.html", services=services, user=current_user(), active="explore", title="Explore")

@services_bp.get("/services/add")
def add_service_get():
    user = login_required()
    if not user:
        return redirect(url_for("auth.login_get"))
    if user.role != "provider":
        flash(("error", "Only providers can add services."))
        return redirect(url_for("services.explore"))

    return render_template("services/add_service.html", user=user, active="add", title="Add Service")

@services_bp.post("/services/add")
def add_service_post():
    user = login_required()
    if not user:
        return redirect(url_for("auth.login_get"))
    if user.role != "provider":
        flash(("error", "Only providers can add services."))
        return redirect(url_for("services.explore"))

    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    category = request.form.get("category", "").strip()
    duration_min = int(request.form.get("duration_min") or 60)
    price_cents = int(request.form.get("price_cents") or 0)
    currency = request.form.get("currency", "GBP").strip().upper()

    if not title or not description or not category:
        flash(("error", "Title, description and category are required."))
        return redirect(url_for("services.add_service_get"))

    image_url = None
    file = request.files.get("image")
    if file and file.filename:
        if not allowed_image(file.filename):
            flash(("error", "Invalid image format."))
            return redirect(url_for("services.add_service_get"))

        os.makedirs(current_app.config["UPLOAD_FOLDER"], exist_ok=True)
        safe_name = secure_filename(file.filename)
        filename = f"{user.id}_{int(datetime.utcnow().timestamp())}_{safe_name}"
        save_path = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
        file.save(save_path)
        image_url = f"/static/uploads/services/{filename}"

    svc = Service(
        provider_id=user.id,
        title=title,
        description=description,
        category=category,
        duration_min=duration_min,
        price_cents=price_cents,
        currency=currency,
        image_url=image_url
    )
    db.session.add(svc)
    db.session.commit()

    flash(("success", "Service added."))
    return redirect(url_for("dashboard.provider_dashboard"))

@services_bp.get("/service/<int:service_id>")
def service_detail(service_id):
    service = Service.query.get_or_404(service_id)
    provider = User.query.get(service.provider_id)
    reviews = Review.query.filter_by(service_id=service_id).order_by(Review.created_at.desc()).all()

    return render_template(
        "services/service_detail.html",
        service=service,
        provider=provider,
        reviews=[
            {
                "user_name": User.query.get(r.seeker_id).name,
                "stars": r.stars,
                "comment": r.comment
            } for r in reviews
        ],
        user=current_user(),
        title=service.title
    )

@services_bp.post("/service/<int:service_id>/review")
def add_review(service_id):
    user = login_required()
    if not user:
        return redirect(url_for("auth.login_get"))

    stars = int(request.form.get("stars") or 5)
    comment = request.form.get("comment", "").strip()

    if not comment:
        flash(("error", "Comment cannot be empty."))
        return redirect(url_for("services.service_detail", service_id=service_id))

    review = Review(
        service_id=service_id,
        seeker_id=user.id,
        stars=max(1, min(5, stars)),
        comment=comment
    )
    db.session.add(review)
    db.session.commit()

    flash(("success", "Review posted."))
    return redirect(url_for("services.service_detail", service_id=service_id))

# minimal booking endpoint (no booking UI yet)
@services_bp.post("/book/<int:service_id>")
def book_service(service_id):
    user = login_required()
    if not user:
        return redirect(url_for("auth.login_get"))
    if user.role != "customer":
        flash(("error", "Only customers can book."))
        return redirect(url_for("services.service_detail", service_id=service_id))

    service = Service.query.get_or_404(service_id)
    start_at = datetime.utcnow() + timedelta(days=1)
    end_at = start_at + timedelta(minutes=service.duration_min)

    booking = Booking(
        service_id=service.id,
        seeker_id=user.id,
        provider_id=service.provider_id,
        start_at=start_at,
        end_at=end_at,
        total_cents=service.price_cents,
        status="confirmed"
    )
    db.session.add(booking)
    db.session.commit()

    flash(("success", "Booking created."))
    return redirect(url_for("dashboard.seeker_dashboard"))
