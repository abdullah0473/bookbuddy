from flask import Blueprint, render_template, session, redirect, url_for, flash
from models import User, Service, Booking

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")

def current_user():
    uid = session.get("user_id")
    return User.query.get(uid) if uid else None

@dashboard_bp.get("/")
def dashboard_root():
    user = current_user()
    if not user:
        flash(("error", "Please login first."))
        return redirect(url_for("auth.login_get"))
    if user.role == "provider":
        return redirect(url_for("dashboard.provider_dashboard"))
    return redirect(url_for("dashboard.seeker_dashboard"))

@dashboard_bp.get("/seeker")
def seeker_dashboard():
    user = current_user()
    if not user:
        return redirect(url_for("auth.login_get"))

    upcoming = Booking.query.filter_by(seeker_id=user.id).order_by(Booking.start_at.desc()).limit(10).all()
    past = []

    stats = {
        "upcoming": len(upcoming),
        "past": len(past),
        "spent_cents": sum(b.total_cents for b in upcoming)
    }

    return render_template(
        "dashboard/seeker.html",
        user=user,
        stats=stats,
        upcoming=[
            {
                "service_title": b.service.title,
                "provider_name": b.service.provider.name,
                "start_at": b.start_at.strftime("%Y-%m-%d %H:%M"),
                "status": b.status
            } for b in upcoming
        ],
        past=[],
        title="Customer Dashboard"
    )

@dashboard_bp.get("/provider")
def provider_dashboard():
    user = current_user()
    if not user:
        return redirect(url_for("auth.login_get"))
    if user.role != "provider":
        flash(("error", "Providers only."))
        return redirect(url_for("dashboard.seeker_dashboard"))

    services = Service.query.filter_by(provider_id=user.id).all()
    upcoming = Booking.query.filter_by(provider_id=user.id).order_by(Booking.start_at.desc()).limit(10).all()

    stats = {
        "services": len(services),
        "upcoming": len(upcoming),
        "earnings_cents": sum(b.total_cents for b in upcoming)
    }

    return render_template(
        "dashboard/provider.html",
        user=user,
        stats=stats,
        services=services,
        upcoming=[
            {
                "service_title": b.service.title,
                "seeker_name": b.seeker.name,
                "start_at": b.start_at.strftime("%Y-%m-%d %H:%M"),
                "status": b.status
            } for b in upcoming
        ],
        title="Provider Dashboard"
    )
