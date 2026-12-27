PCOS-Twin — Ruby account persistence patch

IMPORTANT: This patch does not include or replace routes.py because the uploaded ZIP's routes.py is older than the database-backed version you shared in chat. Apply the route instructions below to your CURRENT app/routes.py.

1) Add imports near the top of app/routes.py:
    from app.extensions import db
    from app.models import RubySettings

2) Use this complete default and getter (replace your current DEFAULT_RUBY and get_ruby):

DEFAULT_RUBY = {
    "hair": "long",
    "hairColor": "#38251f",
    "outfit": "lavender",
    "skin": "#f6d0b5",
    "makeup": "natural",
    "earrings": "pearl",
    "expression": "happy",
    "background": "pink",
    "pose": "normal",
}

def get_ruby():
    user_id = session.get("user_id")
    if not user_id:
        return DEFAULT_RUBY.copy()
    record = RubySettings.query.filter_by(user_id=user_id).first()
    if not record or not isinstance(record.settings, dict):
        return DEFAULT_RUBY.copy()
    return {**DEFAULT_RUBY, **record.settings}

3) Replace your current customize() route with:

@main.route("/customize", methods=["GET", "POST"])
def customize():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        ruby = {
            "hair": request.form.get("hair", DEFAULT_RUBY["hair"]),
            "hairColor": request.form.get("hairColor", DEFAULT_RUBY["hairColor"]),
            "outfit": request.form.get("outfit", DEFAULT_RUBY["outfit"]),
            "skin": request.form.get("skin", DEFAULT_RUBY["skin"]),
            "makeup": request.form.get("makeup", DEFAULT_RUBY["makeup"]),
            "earrings": request.form.get("earrings", DEFAULT_RUBY["earrings"]),
            "expression": request.form.get("expression", DEFAULT_RUBY["expression"]),
            "background": request.form.get("background", DEFAULT_RUBY["background"]),
            "pose": request.form.get("pose", DEFAULT_RUBY["pose"]),
        }
        record = RubySettings.query.filter_by(user_id=user_id).first()
        try:
            if record:
                record.settings = ruby
            else:
                db.session.add(RubySettings(user_id=user_id, settings=ruby))
            db.session.commit()
        except Exception:
            db.session.rollback()
            current_app.logger.exception("Could not save Ruby settings")
            flash("Could not save Ruby. Please try again.", "error")
            return redirect(url_for("main.customize"))
        flash("Your Ruby has been saved!", "success")
        return redirect(url_for("main.profile"))

    return render_template("customize.html", ruby=get_ruby())

4) Ensure routes.py imports current_app and flash from flask. If not, add them to its existing flask import list:
    from flask import current_app, flash

5) The existing RubySettings model has a JSON default with only five settings. This route explicitly stores all nine, so no database migration is required. Existing records missing the four new keys are merged with DEFAULT_RUBY by get_ruby().

6) Replace the four files in this patch at the same relative paths. Do not replace your whole project. Keep .env out of future ZIP uploads.

KNOWN LIMITATION: The existing ruby-studio.js hairstyle loader currently downloads alternate hairstyle VRM assets but does not attach their meshes to the main avatar. This patch preserves that existing behaviour; it does not claim to make alternate hairstyles visibly attach. Makeup is also currently saved as a selection only because the current model has no makeup texture layer. Profile preview applies hair/skin/outfit material colours and facial expression; it does not yet render alternate hair assets, earrings, background or pose in the profile card.
