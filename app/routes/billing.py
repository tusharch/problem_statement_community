from datetime import datetime, timezone
import hashlib
import hmac

import requests
from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.extensions import csrf, db

billing_bp = Blueprint("billing", __name__, url_prefix="/billing")


@billing_bp.route("/pricing")
def pricing():
    price = current_app.config["SUBSCRIPTION_PRICE_MONTHLY"]
    paddle_configured = bool(
        current_app.config.get("PADDLE_CHECKOUT_URL")
        or (
            current_app.config.get("PADDLE_API_KEY")
            and current_app.config.get("PADDLE_PRICE_ID")
        )
    )
    return render_template(
        "billing/pricing.html",
        price=price,
        paddle_configured=paddle_configured,
    )


@billing_bp.route("/checkout")
@login_required
def checkout():
    """Redirect to Paddle checkout or demo subscribe."""
    checkout_url = current_app.config.get("PADDLE_CHECKOUT_URL")
    if checkout_url:
        sep = "&" if "?" in checkout_url else "?"
        return redirect(
            f"{checkout_url}{sep}customer_email={current_user.email}"
            f"&passthrough={current_user.id}"
        )

    api_key = current_app.config.get("PADDLE_API_KEY")
    price_id = current_app.config.get("PADDLE_PRICE_ID")
    if api_key and price_id:
        return _paddle_api_checkout(api_key, price_id)

    return redirect(url_for("billing.subscribe_demo"))


def _paddle_api_checkout(api_key, price_id):
    env = current_app.config.get("PADDLE_ENVIRONMENT", "sandbox")
    base = (
        "https://sandbox-api.paddle.com"
        if env == "sandbox"
        else "https://api.paddle.com"
    )
    try:
        resp = requests.post(
            f"{base}/transactions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "items": [{"price_id": price_id, "quantity": 1}],
                "customer_email": current_user.email,
                "custom_data": {"user_id": str(current_user.id)},
            },
            timeout=15,
        )
        data = resp.json()
        checkout = data.get("data", {}).get("checkout", {}).get("url")
        if checkout:
            return redirect(checkout)
    except requests.RequestException:
        pass
    flash("Paddle checkout unavailable. Using demo mode.", "warning")
    return redirect(url_for("billing.subscribe_demo"))


@billing_bp.route("/subscribe", methods=["POST"])
@login_required
def subscribe_demo():
    if current_user.is_subscriber:
        flash("You're already subscribed.", "info")
        return redirect(url_for("main.index"))

    current_user.is_subscriber = True
    current_user.subscription_started_at = datetime.now(timezone.utc)
    db.session.commit()
    flash("Welcome to ProblemForge Pro!", "success")
    return redirect(url_for("problems.new_problem"))


@billing_bp.route("/cancel", methods=["POST"])
@login_required
def cancel():
    current_user.is_subscriber = False
    current_user.subscription_started_at = None
    db.session.commit()
    flash("Subscription cancelled.", "info")
    return redirect(url_for("billing.pricing"))


@billing_bp.route("/webhook/paddle", methods=["POST"])
@csrf.exempt
def paddle_webhook():
    secret = current_app.config.get("PADDLE_WEBHOOK_SECRET", "")
    payload = request.get_data()
    signature = request.headers.get("Paddle-Signature", "")

    if secret and not _verify_paddle_signature(payload, signature, secret):
        return {"error": "invalid signature"}, 403

    event = request.get_json(silent=True) or {}
    event_type = event.get("event_type") or event.get("alert_name", "")

    if event_type in (
        "transaction.completed",
        "subscription.created",
        "subscription_payment_succeeded",
    ):
        _activate_from_paddle(event)
    elif event_type in ("subscription.canceled", "subscription_cancelled"):
        _deactivate_from_paddle(event)

    return {"ok": True}


def _verify_paddle_signature(payload, signature_header, secret):
    if not signature_header:
        return False
  # Paddle Billing v2 signature verification (simplified)
    try:
        parts = dict(p.split("=") for p in signature_header.split(";"))
        ts = parts.get("h1") or parts.get("ts", "")
        sig = parts.get("h1") if "h1" in parts else signature_header
        expected = hmac.new(
            secret.encode(), payload, hashlib.sha256
        ).hexdigest()
        return hmac.compare_digest(sig, expected)
    except (ValueError, AttributeError):
        return False


def _activate_from_paddle(event):
    from app.models import User

    data = event.get("data") or event
    custom = data.get("custom_data") or {}
    user_id = custom.get("user_id")
    email = (data.get("customer") or {}).get("email") or data.get("email")

    user = None
    if user_id:
        user = db.session.get(User, int(user_id))
    elif email:
        user = User.query.filter_by(email=email.lower()).first()

    if user:
        user.is_subscriber = True
        user.subscription_started_at = datetime.now(timezone.utc)
        db.session.commit()


def _deactivate_from_paddle(event):
    from app.models import User

    data = event.get("data") or event
    custom = data.get("custom_data") or {}
    user_id = custom.get("user_id")
    if user_id:
        user = db.session.get(User, int(user_id))
        if user:
            user.is_subscriber = False
            db.session.commit()


@billing_bp.route("/success")
@login_required
def success():
    flash("Payment received! Welcome to the community.", "success")
    return redirect(url_for("problems.new_problem"))
