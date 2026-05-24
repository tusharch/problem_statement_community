from datetime import datetime, timezone

from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from app.extensions import db

billing_bp = Blueprint("billing", __name__, url_prefix="/billing")


@billing_bp.route("/pricing")
def pricing():
    from flask import current_app

    price = current_app.config["SUBSCRIPTION_PRICE_MONTHLY"]
    return render_template("billing/pricing.html", price=price)


@billing_bp.route("/subscribe", methods=["POST"])
@login_required
def subscribe():
    """Demo subscription — replace with Stripe in production."""
    if current_user.is_subscriber:
        flash("You're already subscribed.", "info")
        return redirect(url_for("main.index"))

    current_user.is_subscriber = True
    current_user.subscription_started_at = datetime.now(timezone.utc)
    db.session.commit()
    flash(
        "Welcome to ProblemForge Pro! You can now post, critique, and collaborate.",
        "success",
    )
    return redirect(url_for("problems.new_problem"))


@billing_bp.route("/cancel", methods=["POST"])
@login_required
def cancel():
    current_user.is_subscriber = False
    current_user.subscription_started_at = None
    db.session.commit()
    flash("Subscription cancelled. You can still browse and use free critiques.", "info")
    return redirect(url_for("billing.pricing"))
