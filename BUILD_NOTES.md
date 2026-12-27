# PCOS-Twin Moodboard Match Build

This build focuses on the supplied 12-screen moodboard while preserving the existing welcome page's content and design direction.

## Visual work in this build
- Restored the missing `app/static/css/home.css` referenced by `welcome.html`; the welcome/landing design now has its own rose editorial layout, responsive hero, Ruby art stage, feature tiles, journey cards and footer.
- Reworked the shared top navigation into a clean product navigation: Home, Create Twin, Predict, What-If, Tracker, Insights and Resources, with My Twin/Get Started account action.
- Removed duplicated Privacy navigation items.
- Refined shared module styling to align the newer modules with the moodboard's rose, blush, white-card and serif-heading visual system.
- Kept the existing page templates for prediction, avatar customization and results.

## Functional modules present
- Prediction, result, account profile and avatar customization (existing workflows).
- What-If scenario save.
- Health tracker with a month-view cycle calendar and period/symptom/predicted entries.
- Insights with risk/sleep trend canvases and per-user history.
- Learning Hub.
- Persistent reminder records.
- Profile/settings and privacy preferences.
- JSON export of account data.
- Printable report (browser Print / Save as PDF).

## ML protection
The existing `ml/` and `data/` directories have not been modified. Their files were compared byte-for-byte against the original uploaded ZIP.

## Checks performed
- Python syntax compilation: passed.
- Jinja template syntax parse: passed.
- Template `url_for` endpoint references: no missing main/auth endpoint names found.
- ZIP integrity test: passed.

## Still required before public deployment
Flask and Flask-SQLAlchemy are not installed in the packaging environment, so full runtime tests and browser end-to-end tests could not be run here. Security review, CSRF implementation, OTP rate limiting, true server-generated PDF, notification delivery, account deletion and production privacy/legal review remain outstanding. Treat this as a local test build, not a production-certified release.
