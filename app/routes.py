from flask import redirect, url_for
import os
import json
from datetime import datetime
from copy import deepcopy
import shap




from app.extensions import db
from app.models import RubySettings, User, UserProfile, PredictionRecord, WellnessEntry, TwinScenario, ReminderEntry, CycleEntry, PrivacyPreference

import numpy as np
import pandas as pd
import joblib

from flask import (
    Blueprint,
    render_template,
    request,
    jsonify,
    redirect,
    url_for,
    session,
    current_app,
    flash,
)


# ============================================================
# BLUEPRINT
# ============================================================

main = Blueprint("main", __name__)


# ============================================================
# PATHS
# ============================================================

BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)

MODEL_PATH = os.path.join(
    BASE_DIR,
    "ml",
    "model",
    "pcos_random_forest.pkl"
)

DATA_PATH = os.path.join(
    BASE_DIR,
    "data",
    "processed",
    "cleaned_pcos_data.csv"
)

METRICS_PATH = os.path.join(
    BASE_DIR,
    "ml",
    "model",
    "final_model_metrics.json"
)


# ============================================================
# LOAD MODEL
# ============================================================

model = None
feature_names = []


def load_model():

    global model
    global feature_names

    if model is not None:
        return

    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            f"Model not found:\n{MODEL_PATH}"
        )

    model = joblib.load(MODEL_PATH)

    if hasattr(model, "feature_names_in_"):
        feature_names = list(
            model.feature_names_in_
        )


# ============================================================
# LOAD TRAINING DATA FOR MEDIAN FALLBACKS
# ============================================================

defaults = {}


def load_defaults():

    global defaults

    if defaults:
        return

    try:

        df = pd.read_csv(DATA_PATH)

        for column in df.columns:

            numeric = pd.to_numeric(
                df[column],
                errors="coerce"
            )

            if numeric.notna().any():

                defaults[column] = float(
                    numeric.median()
                )

    except Exception:

        defaults = {}


# ============================================================
# FALLBACK VALUES
# ============================================================

FALLBACKS = {

    "Age (yrs)": 31.0,

    "Weight (Kg)": 59.0,

    "Height(Cm)": 156.0,

    "BMI": 24.2,

    "Blood Group": 15.0,

    "Pulse rate(bpm)": 72.0,

    "RR (breaths/min)": 18.0,

    "Hb(g/dl)": 11.0,

    "Cycle(R/I)": 2.0,

    "Cycle length(days)": 5.0,

    "Marraige Status (Yrs)": 7.0,

    "Pregnant(Y/N)": 0.0,

    "No. of aborptions": 0.0,

    "I beta-HCG(mIU/mL)": 1.99,

    "II beta-HCG(mIU/mL)": 1.99,

    "FSH(mIU/mL)": 4.85,

    "LH(mIU/mL)": 2.30,

    "FSH/LH": 2.17,

    "Hip(inch)": 36.0,

    "Waist(inch)": 34.0,

    "Waist:Hip Ratio": 0.89,

    "TSH (mIU/L)": 2.5,

    "AMH(ng/mL)": 3.7,

    "PRL(ng/mL)": 21.92,

    "Vit D3 (ng/mL)": 20.0,

    "PRG(mg/mL)": 0.32,

    "RBS(mg/dl)": 90.0,

    "Weight gain(Y/N)": 0.0,

    "hair growth(Y/N)": 0.0,

    "Skin darkening (Y/N)": 0.0,

    "Hair loss(Y/N)": 0.0,

    "Pimples(Y/N)": 0.0,

    "Fast food (Y/N)": 0.0,

    "Reg.Exercise(Y/N)": 0.0,

    "BP _Systolic (mmHg)": 120.0,

    "BP _Diastolic (mmHg)": 80.0,

}


# ============================================================
# MODEL FEATURES
# ============================================================

ULTRASOUND_FEATURES = {

    "Follicle No. (L)",

    "Follicle No. (R)",

    "Avg. F size (L) (mm)",

    "Avg. F size (R) (mm)",

    "Endometrium (mm)",

}


# ============================================================
# FRIENDLY FIELD NAMES
# ============================================================

FRIENDLY_NAMES = {

    "Age (yrs)": "Age",

    "Weight (Kg)": "Weight",

    "Height(Cm)": "Height",

    "Blood Group": "Blood group",

    "Pulse rate(bpm)": "Pulse rate",

    "RR (breaths/min)": "Breathing rate",

    "Hb(g/dl)": "Hemoglobin",

    "Cycle(R/I)": "Cycle regularity",

    "Cycle length(days)": "Cycle length",

    "Marraige Status (Yrs)": "Years married",

    "Pregnant(Y/N)": "Currently pregnant",

    "No. of aborptions": "Previous abortions",

    "I beta-HCG(mIU/mL)": "β-hCG test I",

    "II beta-HCG(mIU/mL)": "β-hCG test II",

    "FSH(mIU/mL)": "FSH",

    "LH(mIU/mL)": "LH",

    "FSH/LH": "FSH : LH ratio",

    "Hip(inch)": "Hip",

    "Waist(inch)": "Waist",

    "Waist:Hip Ratio": "Waist : Hip ratio",

    "TSH (mIU/L)": "TSH",

    "AMH(ng/mL)": "AMH",

    "PRL(ng/mL)": "Prolactin",

    "Vit D3 (ng/mL)": "Vitamin D3",

    "PRG(mg/mL)": "Progesterone",

    "RBS(mg/dl)": "Random blood sugar",

    "Weight gain(Y/N)": "Weight gain",

    "hair growth(Y/N)": "Excess hair growth",

    "Skin darkening (Y/N)": "Skin darkening",

    "Hair loss(Y/N)": "Hair loss",

    "Pimples(Y/N)": "Pimples / acne",

    "Fast food (Y/N)": "Fast food",

    "Reg.Exercise(Y/N)": "Regular exercise",

    "BP _Systolic (mmHg)": "Systolic BP",

    "BP _Diastolic (mmHg)": "Diastolic BP",

}


# ============================================================
# RUBY DEFAULT APPEARANCE
# ============================================================

DEFAULT_RUBY = {
    "hair": "long",
    "hairColor": "#38251f",
    "skin": "#f6d0b5",
    "outfit": "lavender",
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

    ruby_record = RubySettings.query.filter_by(
        user_id=user_id
    ).first()

    if ruby_record and ruby_record.settings:
        return {
            **DEFAULT_RUBY,
            **ruby_record.settings
        }

    return DEFAULT_RUBY.copy()


# ============================================================
# CONVERT VALUE
# ============================================================

def safe_float(value):

    if value is None:
        return None

    if isinstance(value, bool):
        return float(value)

    if isinstance(value, (int, float)):
        if np.isfinite(value):
            return float(value)

        return None

    text = str(value).strip()

    if text == "":
        return None

    try:

        number = float(text)

        if np.isfinite(number):
            return number

    except Exception:
        pass

    return None


# ============================================================
# DEFAULT FOR A MODEL FEATURE
# ============================================================

def get_default(feature):

    load_defaults()

    if feature in defaults:
        return defaults[feature]

    if feature in FALLBACKS:
        return FALLBACKS[feature]

    return 0.0


# ============================================================
# CALCULATE DERIVED FEATURES
# ============================================================

def calculate_derived_values(values):

    weight = safe_float(
        values.get("Weight (Kg)")
    )

    height = safe_float(
        values.get("Height(Cm)")
    )

    if (
        weight is not None
        and height is not None
        and height > 0
    ):

        values["BMI"] = (
            weight /
            ((height / 100.0) ** 2)
        )


    fsh = safe_float(
        values.get("FSH(mIU/mL)")
    )

    lh = safe_float(
        values.get("LH(mIU/mL)")
    )

    if (
        fsh is not None
        and lh is not None
        and lh != 0
    ):

        values["FSH/LH"] = fsh / lh


    waist = safe_float(
        values.get("Waist(inch)")
    )

    hip = safe_float(
        values.get("Hip(inch)")
    )

    if (
        waist is not None
        and hip is not None
        and hip != 0
    ):

        values["Waist:Hip Ratio"] = (
            waist / hip
        )


    return values


# ============================================================
# NORMALIZE USER PROFILE
# ============================================================

def normalize_profile(raw_values):

    load_model()
    load_defaults()

    values = {}

    for feature in feature_names:

        raw = raw_values.get(feature)

        number = safe_float(raw)

        if number is not None:
            values[feature] = number

    calculate_derived_values(values)

    # Fill every missing model feature.
    for feature in feature_names:

        if feature not in values:

            values[feature] = get_default(
                feature
            )

    return values


# ============================================================
# BUILD DATAFRAME
# ============================================================

def dataframe_from_values(values):

    load_model()

    row = {}

    for feature in feature_names:

        value = safe_float(
            values.get(feature)
        )

        if value is None:
            value = get_default(feature)

        row[feature] = value

    df = pd.DataFrame(
        [row],
        columns=feature_names
    )

    return df


# ============================================================
# PREDICT
# ============================================================

def make_prediction(values):

    load_model()

    df = dataframe_from_values(
        values
    )

    prediction = int(
        model.predict(df)[0]
    )

    probabilities = model.predict_proba(
        df
    )[0]

    classes = list(
        model.classes_
    )

    probability_map = {
        int(cls): float(prob)
        for cls, prob in zip(
            classes,
            probabilities
        )
    }

    positive_probability = (
        probability_map.get(1, 0.0)
    )

    negative_probability = (
        probability_map.get(0, 0.0)
    )

    # Human-readable category.
    if positive_probability < 0.30:

        category = "Lower model-estimated risk"

    elif positive_probability < 0.60:

        category = "Intermediate model-estimated risk"

    else:

        category = "Higher model-estimated risk"


    result = {

        "prediction": prediction,

        "prediction_label": (
            "PCOS-positive class"
            if prediction == 1
            else
            "PCOS-negative class"
        ),

        "risk_probability": round(
            positive_probability * 100,
            2
        ),

        "positive_probability": round(
            positive_probability,
            4
        ),

        "negative_probability": round(
            negative_probability,
            4
        ),

        "risk_category": category,

        "timestamp":
            datetime.now().strftime(
                "%d %b %Y, %I:%M %p"
            ),

    }

    return result


# ============================================================
# SAVE PREDICTION TO SESSION HISTORY
# ============================================================

def save_history(result):

    # Keep the latest result in the session for existing page components.
    # The permanent source of truth is PredictionRecord in SQLite.
    history = session.get("history", [])
    entry = {
        "timestamp": result["timestamp"],
        "risk_probability": result["risk_probability"],
        "risk_category": result["risk_category"],
        "prediction": result["prediction"],
    }
    history.insert(0, entry)
    session["history"] = history[:20]
    session.modified = True


def save_prediction_record(user_id, input_features, result):
    """Persist one prediction against the currently authenticated user."""
    if not user_id:
        raise ValueError("A signed-in user is required to save prediction history.")

    record = PredictionRecord(
        user_id=int(user_id),
        input_features=input_features,
        prediction_class=int(result["prediction"]),
        prediction_label=str(result["prediction_label"]),
        positive_probability=float(result["positive_probability"]),
        negative_probability=float(result["negative_probability"]),
        risk_probability=float(result["risk_probability"]),
        risk_category=str(result["risk_category"]),
        model_version="pcos_random_forest",
    )

    try:
        db.session.add(record)
        db.session.commit()
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Prediction history save failed")
        raise


# ============================================================
# HOME
# ============================================================

@main.route("/")
def index():

    return render_template(
        "welcome.html"
    )


# ============================================================
# MEET RUBY
# ============================================================

@main.route("/meet-ruby")
def meet_ruby():

    return render_template(
        "meet_ruby.html",
        ruby=get_ruby()
    )


# ============================================================
# CUSTOMIZE RUBY - DATABASE STORAGE
# ============================================================

@main.route("/customize", methods=["GET", "POST"])
def customize():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        # Persist every option exposed by Ruby Studio for this account only.
        ruby = {
            "hair": request.form.get("hair", DEFAULT_RUBY["hair"]),
            "hairColor": request.form.get("hairColor", DEFAULT_RUBY["hairColor"]),
            "skin": request.form.get("skin", DEFAULT_RUBY["skin"]),
            "outfit": request.form.get("outfit", DEFAULT_RUBY["outfit"]),
            "makeup": request.form.get("makeup", DEFAULT_RUBY["makeup"]),
            "earrings": request.form.get("earrings", DEFAULT_RUBY["earrings"]),
            "expression": request.form.get("expression", DEFAULT_RUBY["expression"]),
            "background": request.form.get("background", DEFAULT_RUBY["background"]),
            "pose": request.form.get("pose", DEFAULT_RUBY["pose"]),
        }
        try:
            record = RubySettings.query.filter_by(user_id=user_id).first()
            if record is None:
                record = RubySettings(user_id=user_id, settings=ruby)
                db.session.add(record)
            else:
                record.settings = ruby
            db.session.commit()
            return redirect(url_for("main.profile"))
        except Exception:
            db.session.rollback()
            raise

    return render_template("customize.html", ruby=get_ruby())


# ============================================================
# USER PROFILE PAGE
# ============================================================

@main.route("/profile")
def profile():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("auth.login"))
    user = User.query.get_or_404(user_id)
    record = UserProfile.query.filter_by(user_id=user_id).first()
    profile_data = record.health_data if record and isinstance(record.health_data, dict) else {}
    account = {"name": user.name, "email": user.email, **profile_data}
    return render_template("profile.html", ruby=get_ruby(), account=account)





@main.route("/api/account-profile", methods=["GET", "POST"])
def account_profile_api():

    # 1. Identify the authenticated user
    user_id = session.get("user_id")

    if not user_id:
        return jsonify({
            "success": False,
            "error": "Authentication required"
        }), 401

    user = db.session.get(User, user_id)

    if not user:
        return jsonify({
            "success": False,
            "error": "User not found"
        }), 404

    # 2. Retrieve this user's profile only
    record = UserProfile.query.filter_by(
        user_id=user_id
    ).first()

    # IMPORTANT: Work with a separate dictionary.
    # This ensures SQLAlchemy detects JSON changes.
    if record and isinstance(record.health_data, dict):
        data = deepcopy(record.health_data)
    else:
        data = {}

    # 3. GET: Retrieve saved profile
    if request.method == "GET":

        return jsonify({
            "success": True,
            "profile": {
                "name": user.name,
                "email": user.email,
                "age": data.get("age", ""),
                "height": data.get("height", ""),
                "weight": data.get("weight", ""),
                "location": data.get("location", ""),
                "photo": data.get("photo", ""),
                "preferences": data.get("preferences", {})
            }
        })

    # 4. POST: Receive profile updates
    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return jsonify({
            "success": False,
            "error": "Invalid profile data"
        }), 400

    try:

        # Update account name separately
        if "name" in payload:
            name = str(payload["name"]).strip()[:100]

            if name:
                user.name = name
                session["user_name"] = name

        # Only permit approved profile fields
        allowed_fields = (
            "age",
            "height",
            "weight",
            "location",
            "photo",
            "preferences"
        )

        for key in allowed_fields:

            if key in payload:
                data[key] = payload[key]

        # 5. Create or update the profile
        if record is None:

            record = UserProfile(
                user_id=user_id,
                health_data=data
            )

            db.session.add(record)

        else:

            # Assign a NEW dictionary, not the old JSON object
            record.health_data = deepcopy(data)

        # 6. Commit changes
        db.session.commit()

        current_app.logger.info(
            "Profile successfully saved for user_id=%s",
            user_id
        )

        return jsonify({
            "success": True,
            "message": "Profile saved successfully",
            "profile": {
                "name": user.name,
                "email": user.email,
                **data
            }
        }), 200

    except Exception:

        db.session.rollback()

        current_app.logger.exception(
            "Profile save failed for user_id=%s",
            user_id
        )

        return jsonify({
            "success": False,
            "error": "Could not save profile"
        }), 500







# ============================================================
# PREDICTION PAGE
# ============================================================

@main.route("/prediction", methods=["GET"])
def prediction():
    uid = session.get("user_id")
    profile_defaults = {}

    if uid:
        record = UserProfile.query.filter_by(user_id=uid).first()
        if record and isinstance(record.health_data, dict):
            profile_defaults = {
                "age": record.health_data.get("age", ""),
                "height": record.health_data.get("height", ""),
                "weight": record.health_data.get("weight", ""),
            }

    return render_template(
        "prediction.html",
        ruby=get_ruby(),
        profile_defaults=profile_defaults
    )





# ============================================================
# DASHBOARD
# ============================================================

@main.route("/dashboard")
def dashboard():
    uid = session.get("user_id")

    records = (
        PredictionRecord.query
        .filter_by(user_id=uid)
        .order_by(PredictionRecord.created_at.desc())
        .limit(100)
        .all()
    )

    latest = records[0] if records else None
    prediction = None
    if latest:
        prediction = {
            "risk_probability": latest.risk_probability,
            "risk_category": latest.risk_category,
            "timestamp": latest.created_at.strftime("%d %b %Y, %I:%M %p") if latest.created_at else "",
            "prediction": latest.prediction_class,
            "prediction_label": latest.prediction_label,
        }

    history_items = [{
        "timestamp": record.created_at.strftime("%d %b %Y, %I:%M %p") if record.created_at else "",
        "risk_probability": record.risk_probability,
        "risk_category": record.risk_category,
        "prediction": record.prediction_class,
        "prediction_label": record.prediction_label,
    } for record in records]

    return render_template(
        "dashboard.html",
        ruby=get_ruby(),
        prediction=prediction,
        history=history_items,
        features=feature_names
    )


# ============================================================
# SAVE PROFILE + PREDICT
# ============================================================

@main.route(
    "/api/predict",
    methods=["POST"]
)
def api_predict():

    try:

        payload = request.get_json(
            silent=True
        )

        if not payload:
            payload = {}


        # Frontend may send:
        # {"features": {...}}
        if "features" in payload:
            raw_values = payload["features"]

        else:
            raw_values = payload


        if not isinstance(
            raw_values,
            dict
        ):

            return jsonify({
                "success": False,
                "error":
                    "Invalid profile data."
            }), 400


        values = normalize_profile(
            raw_values
        )


        # Save profile.
        session["profile"] = values


        # Calculate prediction.
        result = make_prediction(
            values
        )


        session["prediction"] = result

        save_prediction_record(
            session.get("user_id"),
            values,
            result
        )

        save_history(result)
        session.modified = True


        return jsonify({

            "success": True,

            "result": result,

            "prediction": result,

            "features": values,

        })


    except Exception as exc:

        return jsonify({

            "success": False,

            "error":
                str(exc),

        }), 500





# ============================================================
# RUN PREDICTION FROM PAGE
# ============================================================

@main.route("/api/run-prediction", methods=["POST"])
def run_prediction():
    try:
        data = request.get_json(silent=True) or {}
        features = data.get("features")

        if not isinstance(features, dict) or not features:
            return jsonify({
                "success": False,
                "error": "Please submit your assessment details."
            }), 400

        # Generate prediction using submitted form data.
        result = make_prediction(features)

        # Keep a session copy for the current page and a permanent SQLite record.
        session["prediction"] = result

        save_prediction_record(
            session.get("user_id"),
            features,
            result
        )

        save_history(result)
        session.modified = True

        return jsonify({
            "success": True,
            "result": result,
            "prediction": result
        })

    except Exception as exc:
        return jsonify({
            "success": False,
            "error": str(exc)
        }), 500



# ============================================================
# SHAP EXPLANATION
# ============================================================

@main.route(
    "/api/shap",
    methods=["GET", "POST"]
)
def api_shap():

    try:

        load_model()


        # SHAP imported here so the whole application
        # can still display pages if SHAP isn't installed.
        import shap


        profile = session.get(
            "profile"
        )

        if not profile:

            return jsonify({

                "success": False,

                "error":
                    "Complete your health profile first."

            }), 400


        df = dataframe_from_values(
            profile
        )


        explainer = shap.TreeExplainer(
            model
        )


        shap_values = explainer.shap_values(
            df
        )


        # SHAP output can differ between
        # SHAP versions and classification models.
        values = None


        if isinstance(
            shap_values,
            list
        ):

            # Usually [negative_class, positive_class]
            if len(shap_values) > 1:

                values = np.asarray(
                    shap_values[1]
                )[0]

            else:

                values = np.asarray(
                    shap_values[0]
                )[0]


        else:

            arr = np.asarray(
                shap_values
            )


            if arr.ndim == 1:

                values = arr


            elif arr.ndim == 2:

                values = arr[0]


            elif arr.ndim == 3:

                # Newer SHAP versions may return:
                # samples × features × classes

                if arr.shape[-1] > 1:

                    values = arr[
                        0,
                        :,
                        1
                    ]

                else:

                    values = arr[
                        0,
                        :,
                        0
                    ]


        if values is None:

            raise ValueError(
                "Unable to interpret SHAP output."
            )


        values = np.asarray(
            values,
            dtype=float
        )


        explanation = []


        for feature, contribution in zip(
            feature_names,
            values
        ):

            contribution = float(
                contribution
            )


            explanation.append({

                "feature":
                    feature,

                "name":
                    FRIENDLY_NAMES.get(
                        feature,
                        feature
                    ),

                "value":
                    float(
                        profile.get(
                            feature,
                            get_default(feature)
                        )
                    ),

                "contribution":
                    round(
                        contribution,
                        6
                    ),

                "direction":
                    (
                        "toward"
                        if contribution > 0
                        else
                        "away"
                    ),

            })


        explanation.sort(
            key=lambda x:
                abs(
                    x["contribution"]
                ),
            reverse=True
        )


        # Calculate base value where available.
        base_value = None


        try:

            base = explainer.expected_value

            if isinstance(
                base,
                (list, np.ndarray)
            ):

                base = np.asarray(
                    base
                ).flatten()

                if len(base) > 1:
                    base = base[1]
                else:
                    base = base[0]

            base_value = float(base)

        except Exception:

            base_value = None


        return jsonify({

            "success": True,

            "explanations":
                explanation,

            "shap_values":
                explanation,

            "base_value":
                base_value,

        })


    except ImportError:

        return jsonify({

            "success": False,

            "error":
                "SHAP is not installed. Run: pip install shap"

        }), 500


    except Exception as exc:

        return jsonify({

            "success": False,

            "error":
                str(exc)

        }), 500


# ============================================================
# EXPLAIN PAGE
# ============================================================

@main.route("/explain")
def explain():
    prediction_result = session.get("prediction") or {}
    shap_features = []

    try:
        base_features = session.get("last_features") or prediction_result.get("features") or {}
        if model is not None and feature_names and base_features:
            import pandas as pd
            import numpy as np
            import shap

            row = {col: base_features.get(col, 0) for col in feature_names}
            X = pd.DataFrame([row], columns=feature_names)
            explainer = shap.TreeExplainer(model)
            shap_vals = explainer.shap_values(X)

            if isinstance(shap_vals, list):
                row_vals = shap_vals[1][0]
            elif len(np.shape(shap_vals)) == 3:
                row_vals = shap_vals[0, :, 1]
            else:
                row_vals = shap_vals[0]

            pairs = sorted(zip(feature_names, row_vals), key=lambda x: abs(x[1]), reverse=True)[:8]
            max_abs = max((abs(v) for _, v in pairs), default=1.0) or 1.0
            for col, val in pairs:
                shap_features.append({
                    "name": col,
                    "raw": round(float(val), 4),
                    "direction": "up" if val > 0 else "down",
                    "contribution": round((abs(val) / max_abs) * 100, 1)
                })
    except Exception as e:
        print("SHAP explain error:", e)

    return render_template(
        "explain.html",
        ruby=get_ruby(),
        prediction=prediction_result,
        shap_features=shap_features
    )


# ============================================================
# TWIN LAB PAGE
# ============================================================

@main.route("/twin-lab")
def twin_lab():

    return render_template(
        "twin_lab.html",
        ruby=get_ruby(),
        prediction=session.get(
            "prediction"
        )
    )


# ============================================================
# TWIN LAB API
# ============================================================

@main.route(
    "/api/twin-lab",
    methods=["POST"]
)
def twin_lab_api():

    try:

        load_model()


        current_profile = session.get(
            "profile"
        )

        if not current_profile:

            return jsonify({

                "success": False,

                "error":
                    "Complete your health profile first."

            }), 400


        payload = request.get_json(
            silent=True
        ) or {}


        changes = payload.get(
            "changes",
            payload
        )


        if not isinstance(
            changes,
            dict
        ):

            return jsonify({

                "success": False,

                "error":
                    "Invalid Twin scenario."

            }), 400


        scenario = dict(
            current_profile
        )


        # Only allow variables the current model actually uses.
        supported = {

            "Reg.Exercise(Y/N)",

            "Fast food (Y/N)",

            "Weight gain(Y/N)",

            "hair growth(Y/N)",

        }


        for feature in supported:

            if feature in changes:

                number = safe_float(
                    changes[feature]
                )

                if number is not None:

                    scenario[feature] = number


        calculate_derived_values(
            scenario
        )


        before = make_prediction(
            current_profile
        )

        after = make_prediction(
            scenario
        )


        difference = round(

            after["risk_probability"]
            -
            before["risk_probability"],

            2

        )


        return jsonify({

            "success": True,

            "before": before,

            "after": after,

            "scenario": scenario,

            "difference":
                difference,

        })


    except Exception as exc:

        return jsonify({

            "success": False,

            "error":
                str(exc)

        }), 500


# ============================================================
# WELLNESS PAGE
# ============================================================

@main.route("/wellness")
def wellness():

    return render_template(
        "wellness.html",
        ruby=get_ruby(),
        wellness=session.get(
            "wellness",
            {}
        )
    )


# ============================================================
# WELLNESS API
# ============================================================

@main.route(
    "/api/wellness",
    methods=["GET", "POST"]
)
def wellness_api():

    if request.method == "GET":

        return jsonify({

            "success": True,

            "wellness":
                session.get(
                    "wellness",
                    {}
                )

        })


    try:

        payload = request.get_json(
            silent=True
        ) or {}


        wellness = {

            "sleep":
                safe_float(
                    payload.get("sleep")
                ),

            "water":
                safe_float(
                    payload.get("water")
                ),

            "exercise":
                safe_float(
                    payload.get("exercise")
                ),

            "yoga":
                safe_float(
                    payload.get("yoga")
                ),

            "protein":
                safe_float(
                    payload.get("protein")
                ),

            "fiber":
                safe_float(
                    payload.get("fiber")
                ),

            "fat":
                safe_float(
                    payload.get("fat")
                ),

            "updated_at":
                datetime.now().strftime(
                    "%d %b %Y, %I:%M %p"
                ),

        }


        session["wellness"] = wellness

        session.modified = True


        return jsonify({

            "success": True,

            "wellness":
                wellness,

        })


    except Exception as exc:

        return jsonify({

            "success": False,

            "error":
                str(exc)

        }), 500


@main.route("/history")
def history():
    uid = session.get("user_id")

    if not uid:
        return redirect(url_for("auth.login"))

    records = (
        PredictionRecord.query
        .filter_by(user_id=uid)
        .order_by(PredictionRecord.created_at.desc())
        .limit(100)
        .all()
    )

    history_items = [{
        "id": record.id,
        "timestamp": record.created_at.strftime("%d %b %Y, %I:%M %p") if record.created_at else "",
        "risk_probability": record.risk_probability,
        "risk_category": record.risk_category,
        "prediction": record.prediction_class,
        "prediction_label": record.prediction_label,
    } for record in records]

    return render_template(
        "history.html",
        ruby=get_ruby(),
        history=history_items
    )



    # ============================================================
# DELETE PREDICTION HISTORY
# ============================================================

@main.route("/history/<int:prediction_id>/delete", methods=["POST"])
def delete_prediction(prediction_id):
    uid = session.get("user_id")

    if not uid:
        return redirect(url_for("auth.login"))

    record = PredictionRecord.query.filter_by(
        id=prediction_id,
        user_id=uid
    ).first()

    if record is None:
        flash("Prediction not found.", "error")
        return redirect(url_for("main.history"))

    try:
        db.session.delete(record)
        db.session.commit()
        flash("Prediction deleted successfully.", "success")
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Prediction deletion failed")
        flash("Could not delete prediction.", "error")

    return redirect(url_for("main.history"))

# ============================================================
# TWIN PROFILE
# ============================================================

@main.route("/twin")
def twin_profile():

    return render_template(
        "twin_profile.html",
        ruby=get_ruby(),
        profile=session.get(
            "profile",
            {}
        ),
        prediction=session.get(
            "prediction"
        ),
        wellness=session.get(
            "wellness",
            {}
        )
    )


# ============================================================
# MODEL INFORMATION
# ============================================================

@main.route("/model-info")
def model_info():

    load_model()


    metrics = {}


    if os.path.exists(
        METRICS_PATH
    ):

        try:

            with open(
                METRICS_PATH,
                "r",
                encoding="utf-8"
            ) as file:

                metrics = json.load(
                    file
                )

        except Exception:

            metrics = {}


    return jsonify({

        "model":
            "Random Forest",

        "model_file":
            "pcos_random_forest.pkl",

        "features":
            feature_names,

        "feature_count":
            len(feature_names),

        "ultrasound_excluded":
            list(
                ULTRASOUND_FEATURES
            ),

        "metrics":
            metrics,

    })


# ============================================================
# RESET
# ============================================================

@main.route("/reset")
def reset():

    session.clear()

    return redirect(
        url_for("main.index")
    )


# ============================================================
# HEALTH CHECK
# ============================================================

@main.route("/health")
def health():

    try:

        load_model()

        return jsonify({

            "status": "ok",

            "model_loaded":
                model is not None,

            "feature_count":
                len(feature_names),

        })

    except Exception as exc:

        return jsonify({

            "status": "error",

            "error":
                str(exc)

        }), 500



@main.route("/result")
def result():
    prediction_result = session.get("prediction")

    if not prediction_result:
        return redirect(url_for("main.prediction"))

    shap_features = []
    try:
        base_features = session.get("last_features") or prediction_result.get("features") or {}

        if model is not None and feature_names and base_features:
            import pandas as pd
            import numpy as np
            import shap

            row = {col: base_features.get(col, 0) for col in feature_names}
            X = pd.DataFrame([row], columns=feature_names)

            explainer = shap.TreeExplainer(model)
            shap_vals = explainer.shap_values(X)

            if isinstance(shap_vals, list):
                row_vals = shap_vals[1][0]
            elif len(np.shape(shap_vals)) == 3:
                row_vals = shap_vals[0, :, 1]
            else:
                row_vals = shap_vals[0]

            pairs = list(zip(feature_names, row_vals))
            pairs.sort(key=lambda item: abs(item[1]), reverse=True)

            top_pairs = pairs[:8]
            max_abs = max((abs(v) for _, v in top_pairs), default=1.0) or 1.0

            for col, val in top_pairs:
                pct = round((abs(val) / max_abs) * 100, 1)
                shap_features.append({
                    "name": col,
                    "raw": round(float(val), 4),
                    "direction": "up" if val > 0 else "down",
                    "contribution": pct
                })
    except Exception as e:
        print("SHAP calculation skipped:", e)

    return render_template(
        "result.html",
        prediction=prediction_result,
        ruby=get_ruby(),
        shap_features=shap_features
    )

# ============================================================
# PCOS-TWIN PRODUCT MODULES (account-scoped)
# ============================================================

@main.route("/tracker")
def tracker_page():
    uid = session.get("user_id")
    entries = WellnessEntry.query.filter_by(user_id=uid).order_by(WellnessEntry.created_at.desc()).limit(30).all()
    return render_template("tracker.html", entries=entries, ruby=get_ruby())


@main.route("/api/tracker", methods=["POST"])
def tracker_api():
    uid = session.get("user_id")
    payload = request.get_json(silent=True) or {}
    allowed = ("date", "mood", "symptoms", "energy", "sleep", "notes")
    data = {key: str(payload.get(key, "")).strip()[:1000] for key in allowed}
    try:
        if data.get("sleep"):
            sleep = float(data["sleep"])
            if sleep < 0 or sleep > 24:
                return jsonify(success=False, error="Sleep must be between 0 and 24 hours."), 400
        db.session.add(WellnessEntry(user_id=uid, wellness_data=data))
        db.session.commit()
        return jsonify(success=True)
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Tracker save failed")
        return jsonify(success=False, error="Could not save this entry."), 500


@main.route("/insights")
def insights():
    uid = session.get("user_id")
    predictions = PredictionRecord.query.filter_by(user_id=uid).order_by(PredictionRecord.created_at.desc()).limit(100).all()
    wellness = WellnessEntry.query.filter_by(user_id=uid).order_by(WellnessEntry.created_at.desc()).limit(100).all()
    scenarios = TwinScenario.query.filter_by(user_id=uid).order_by(TwinScenario.created_at.desc()).limit(100).all()
    return render_template("insights.html", predictions=predictions, wellness=wellness, scenarios=scenarios, ruby=get_ruby())


@main.route("/what-if")
def what_if():
    return render_template("what_if.html", ruby=get_ruby())


@main.route("/api/scenarios", methods=["POST"])
def scenario_api():
    uid = session.get("user_id")
    payload = request.get_json(silent=True) or {}
    name = str(payload.get("name", "My scenario")).strip()[:120] or "My scenario"
    changes = {k: str(payload.get(k, ""))[:100] for k in ("sleep", "exercise", "stress")}
    try:
        db.session.add(TwinScenario(user_id=uid, scenario_name=name, changes=changes))
        db.session.commit()
        return jsonify(success=True)
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Scenario save failed")
        return jsonify(success=False, error="Could not save this scenario."), 500


@main.route("/learning")
def learning():
    return render_template("learning.html", ruby=get_ruby())


@main.route("/reminders")
def reminders():
    uid = session.get("user_id")
    items = ReminderEntry.query.filter_by(user_id=uid).order_by(ReminderEntry.due_at.asc()).limit(100).all()
    return render_template("reminders.html", reminders=items, ruby=get_ruby())


@main.route("/api/reminders", methods=["POST"])
def reminder_api():
    uid = session.get("user_id")
    payload = request.get_json(silent=True) or {}
    title = str(payload.get("title", "")).strip()[:160]
    category = str(payload.get("category", "General")).strip()[:40] or "General"
    if not title:
        return jsonify(success=False, error="A reminder title is required."), 400
    due_at = None
    raw_due = str(payload.get("due_at", "")).strip()
    if raw_due:
        try:
            due_at = datetime.fromisoformat(raw_due)
        except ValueError:
            return jsonify(success=False, error="Choose a valid date and time."), 400
    try:
        db.session.add(ReminderEntry(user_id=uid, title=title, category=category, due_at=due_at))
        db.session.commit()
        return jsonify(success=True)
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Reminder save failed")
        return jsonify(success=False, error="Could not save this reminder."), 500


@main.route("/settings")
def settings():
    user = User.query.get(session.get("user_id"))
    return render_template("settings.html", user=user, ruby=get_ruby())


@main.route("/report")
def report():
    uid = session.get("user_id")
    if not uid:
        return redirect(url_for("auth.login"))

    user = db.session.get(User, uid)
    profile_record = UserProfile.query.filter_by(user_id=uid).first()
    profile_data = (
        profile_record.health_data
        if profile_record and isinstance(profile_record.health_data, dict)
        else {}
    )

    predictions = (
        PredictionRecord.query
        .filter_by(user_id=uid)
        .order_by(PredictionRecord.created_at.desc())
        .limit(10)
        .all()
    )
    latest_prediction = predictions[0] if predictions else None
    wellness_count = WellnessEntry.query.filter_by(user_id=uid).count()
    cycle_count = CycleEntry.query.filter_by(user_id=uid).count()

    bmi = None
    try:
        w = float(profile_data.get("weight", 0))
        h = float(profile_data.get("height", 0))
        if w > 0 and h > 0:
            bmi = round(w / ((h / 100.0) ** 2), 1)
    except (TypeError, ValueError):
        bmi = None

    return render_template(
        "report.html",
        user=user,
        profile=profile_data,
        bmi=bmi,
        prediction=latest_prediction,
        predictions=predictions,
        wellness_count=wellness_count,
        cycle_count=cycle_count,
        generated_at=datetime.now().strftime("%d %b %Y, %I:%M %p"),
        ruby=get_ruby(),
    )


@main.route("/api/cycle", methods=["GET", "POST"])
def cycle_api():
    uid = session.get("user_id")
    if request.method == "GET":
        rows = CycleEntry.query.filter_by(user_id=uid).order_by(CycleEntry.entry_date.asc()).all()
        return jsonify(success=True, entries=[{"date": x.entry_date.isoformat(), "type": x.entry_type, "notes": x.notes or ""} for x in rows])
    payload = request.get_json(silent=True) or {}
    try:
        from datetime import date
        entry_date = date.fromisoformat(str(payload.get("date", "")))
        entry_type = str(payload.get("type", "period")).lower()
        if entry_type not in {"period", "symptom", "predicted"}:
            return jsonify(success=False, error="Invalid calendar entry type."), 400
        row = CycleEntry.query.filter_by(user_id=uid, entry_date=entry_date, entry_type=entry_type).first()
        if row is None:
            row = CycleEntry(user_id=uid, entry_date=entry_date, entry_type=entry_type)
            db.session.add(row)
        row.notes = str(payload.get("notes", ""))[:500]
        db.session.commit()
        return jsonify(success=True)
    except ValueError:
        return jsonify(success=False, error="Choose a valid date."), 400
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Cycle entry save failed")
        return jsonify(success=False, error="Could not save cycle entry."), 500


@main.route("/privacy", methods=["GET", "POST"])
def privacy():
    uid = session.get("user_id")
    pref = PrivacyPreference.query.filter_by(user_id=uid).first()
    if pref is None:
        pref = PrivacyPreference(user_id=uid)
        db.session.add(pref)
        db.session.commit()
    if request.method == "POST":
        pref.analytics_consent = request.form.get("analytics_consent") == "on"
        pref.reminder_notifications = request.form.get("reminder_notifications") == "on"
        db.session.commit()
        flash("Privacy preferences saved.", "success")
        return redirect(url_for("main.privacy"))
    return render_template("privacy.html", preferences=pref, ruby=get_ruby())


@main.route("/privacy/export")
def privacy_export():
    uid = session.get("user_id")
    user = User.query.get(uid)
    payload = {
        "account": {"name": user.name, "email": user.email},
        "profile": user.profile.health_data if user and user.profile else {},
        "predictions": [{"created_at": x.created_at.isoformat() if x.created_at else None, "input_features": x.input_features, "risk_probability": x.risk_probability, "risk_category": x.risk_category} for x in PredictionRecord.query.filter_by(user_id=uid).all()],
        "wellness": [{"created_at": x.created_at.isoformat() if x.created_at else None, "data": x.wellness_data} for x in WellnessEntry.query.filter_by(user_id=uid).all()],
        "cycle": [{"date": x.entry_date.isoformat(), "type": x.entry_type, "notes": x.notes} for x in CycleEntry.query.filter_by(user_id=uid).all()],
        "reminders": [{"title": x.title, "due_at": x.due_at.isoformat() if x.due_at else None, "category": x.category, "done": x.is_done} for x in ReminderEntry.query.filter_by(user_id=uid).all()],
    }
    response = jsonify(payload)
    response.headers["Content-Disposition"] = "attachment; filename=pcos-twin-my-data.json"
    return response



@main.route("/welcome")
def welcome():
    return render_template("welcome.html", ruby=get_ruby())


@main.route("/api/twin-simulate", methods=["POST"])
def api_twin_simulate():
    data = request.get_json(silent=True) or {}

    # 1. Start from the user's latest saved input features if available
    base_features = dict(session.get("last_features") or {})

    # 2. Apply the 4 Twin Lab overrides
    allowed_features = [
        "Reg.Exercise(Y/N)",
        "Fast food (Y/N)",
        "Weight gain(Y/N)",
        "hair growth(Y/N)",
    ]
    for key in allowed_features:
        if key in data:
            base_features[key] = int(data[key])

    # 3. Run the real Random Forest model if loaded
    if model is not None and feature_names:
        row = {col: base_features.get(col, 0) for col in feature_names}
        X = pd.DataFrame([row], columns=feature_names)
        prob = float(model.predict_proba(X)[0][1]) * 100.0
        risk = round(prob, 1)
    else:
        # Safe fallback if model variable name differs
        score = 38.0
        score += -14 if base_features.get("Reg.Exercise(Y/N)", 0) == 1 else 4
        score += 15 if base_features.get("Fast food (Y/N)", 0) == 1 else -6
        score += 18 if base_features.get("Weight gain(Y/N)", 0) == 1 else -5
        score += 20 if base_features.get("hair growth(Y/N)", 0) == 1 else -4
        risk = round(max(8.0, min(94.0, score)), 1)

    baseline = float(session.get("last_risk_probability", 38.0))
    category = (
        "Lower Estimated Risk"
        if risk < 35
        else "Higher Estimated Risk"
        if risk >= 65
        else "Moderate Estimated Risk"
    )

    return jsonify({
        "risk_probability": risk,
        "baseline": round(baseline, 1),
        "risk_category": category,
    })


