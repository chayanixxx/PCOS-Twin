from datetime import datetime, timezone

from app.extensions import db


def utc_now():
    return datetime.now(timezone.utc)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(30), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)

    profile = db.relationship(
        "UserProfile", back_populates="user",
        uselist=False, cascade="all, delete-orphan"
    )
    ruby_settings = db.relationship(
        "RubySettings", back_populates="user",
        uselist=False, cascade="all, delete-orphan"
    )
    predictions = db.relationship(
        "PredictionRecord", back_populates="user",
        cascade="all, delete-orphan", order_by="desc(PredictionRecord.created_at)"
    )
    wellness_entries = db.relationship(
        "WellnessEntry", back_populates="user",
        cascade="all, delete-orphan", order_by="desc(WellnessEntry.created_at)"
    )
    twin_scenarios = db.relationship(
        "TwinScenario", back_populates="user",
        cascade="all, delete-orphan", order_by="desc(TwinScenario.created_at)"
    )

    def __repr__(self):
        return f"<User {self.email}>"


class UserProfile(db.Model):
    __tablename__ = "user_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False, unique=True, index=True
    )
    # Store the exact feature keys expected by the existing ML model.
    health_data = db.Column(db.JSON, nullable=False, default=dict)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)

    user = db.relationship("User", back_populates="profile")


class RubySettings(db.Model):
    __tablename__ = "ruby_settings"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False, unique=True, index=True
    )
    settings = db.Column(db.JSON, nullable=False, default=lambda: {
        "hair": "long",
        "outfit": "lavender",
        "makeup": "natural",
        "earrings": "pearl",
        "expression": "happy",
    })
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)

    user = db.relationship("User", back_populates="ruby_settings")


class PredictionRecord(db.Model):
    __tablename__ = "prediction_records"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False, index=True
    )
    # Save the submitted model inputs and output separately for reproducibility.
    input_features = db.Column(db.JSON, nullable=False, default=dict)
    prediction_class = db.Column(db.Integer, nullable=False)
    prediction_label = db.Column(db.String(100), nullable=False)
    positive_probability = db.Column(db.Float, nullable=False)
    negative_probability = db.Column(db.Float, nullable=False)
    risk_probability = db.Column(db.Float, nullable=False)
    risk_category = db.Column(db.String(100), nullable=False)
    model_version = db.Column(db.String(100), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now, index=True)

    user = db.relationship("User", back_populates="predictions")


class WellnessEntry(db.Model):
    __tablename__ = "wellness_entries"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False, index=True
    )
    wellness_data = db.Column(db.JSON, nullable=False, default=dict)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now, index=True)

    user = db.relationship("User", back_populates="wellness_entries")


class TwinScenario(db.Model):
    __tablename__ = "twin_scenarios"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False, index=True
    )
    scenario_name = db.Column(db.String(120), nullable=True)
    changes = db.Column(db.JSON, nullable=False, default=dict)
    before_result = db.Column(db.JSON, nullable=True)
    after_result = db.Column(db.JSON, nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now, index=True)

    user = db.relationship("User", back_populates="twin_scenarios")


class ReminderEntry(db.Model):
    __tablename__ = "reminder_entries"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = db.Column(db.String(160), nullable=False)
    due_at = db.Column(db.DateTime, nullable=True)
    category = db.Column(db.String(40), nullable=False, default="General")
    is_done = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)


class CycleEntry(db.Model):
    __tablename__ = "cycle_entries"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    entry_date = db.Column(db.Date, nullable=False, index=True)
    entry_type = db.Column(db.String(30), nullable=False, default="period")
    notes = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)


class PrivacyPreference(db.Model):
    __tablename__ = "privacy_preferences"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    analytics_consent = db.Column(db.Boolean, nullable=False, default=False)
    reminder_notifications = db.Column(db.Boolean, nullable=False, default=True)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)
