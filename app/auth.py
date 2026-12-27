import os
import secrets
import smtplib
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage

from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for
from werkzeug.security import generate_password_hash, check_password_hash

from app.extensions import db
from app.models import User

auth = Blueprint("auth", __name__, url_prefix="/auth")

def _send_otp(recipient: str, otp: str) -> None:
    host = current_app.config["MAIL_SERVER"]
    port = current_app.config["MAIL_PORT"]
    sender = current_app.config["MAIL_USERNAME"]
    password = current_app.config["MAIL_PASSWORD"]

    message = EmailMessage()
    message["Subject"] = "Your PCOS-Twin verification code"
    message["From"] = sender
    message["To"] = recipient
    message.set_content(
        f"Your PCOS-Twin verification code is {otp}. "
        "It expires in 5 minutes. If you did not request this code, ignore this email."
    )

    with smtplib.SMTP(host, port, timeout=20) as smtp:
        smtp.starttls()
        smtp.login(sender, password)
        smtp.send_message(message)

@auth.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        if not email or "@" not in email:
            flash("Enter a valid email address.", "error")
            return render_template("auth_login.html")

        user = User.query.filter_by(email=email).first()
        if not user:
            session["pending_registration"] = {
                "email": email,
                "name": (request.form.get("name") or "").strip()[:100],
                "phone": (request.form.get("phone") or "").strip()[:30],
            }
        else:
            session["pending_registration"] = {"email": email, "name": user.name, "phone": user.phone or ""}

        otp = f"{secrets.randbelow(1_000_000):06d}"
        session["otp_hash"] = generate_password_hash(otp)
        session["otp_expires"] = (datetime.now(timezone.utc) + timedelta(minutes=5)).timestamp()
        session["otp_attempts"] = 0

        try:
            _send_otp(email, otp)
        except Exception:
            current_app.logger.exception("Could not send login OTP")
            session.pop("otp_hash", None)
            session.pop("otp_expires", None)
            flash("Email delivery failed. Check your local mail configuration and try again.", "error")
            return render_template("auth_login.html")

        flash("Verification code sent. Check your inbox.", "success")
        return redirect(url_for("auth.verify"))

    return render_template("auth_login.html")

@auth.route("/verify", methods=["GET", "POST"])
def verify():
    pending = session.get("pending_registration")
    if not pending or not session.get("otp_hash"):
        flash("Request a new verification code first.", "error")
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        otp = (request.form.get("otp") or "").strip()
        expires = session.get("otp_expires", 0)
        attempts = session.get("otp_attempts", 0)

        if datetime.now(timezone.utc).timestamp() > expires:
            flash("That code has expired. Request a new one.", "error")
            return redirect(url_for("auth.login"))
        if attempts >= 5:
            flash("Too many incorrect attempts. Request a new code.", "error")
            return redirect(url_for("auth.login"))

        session["otp_attempts"] = attempts + 1
        if not (otp.isdigit() and len(otp) == 6 and check_password_hash(session["otp_hash"], otp)):
            flash("Incorrect verification code.", "error")
            return render_template("auth_verify.html")

        user = User.query.filter_by(email=pending["email"]).first()
        if user is None:
            if not pending.get("name"):
                flash("Name is required to create a new account. Start again.", "error")
                return redirect(url_for("auth.login"))
            user = User(name=pending["name"], email=pending["email"], phone=pending.get("phone"))
            db.session.add(user)
            db.session.commit()

        session.clear()
        session["user_id"] = user.id
        session["user_name"] = user.name
        flash("You're signed in.", "success")
        return redirect(url_for("main.dashboard"))

    return render_template("auth_verify.html")

@auth.route("/logout")
def logout():
    session.clear()
    flash("You have been signed out.", "success")
    return redirect(url_for("main.index"))
