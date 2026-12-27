# PCOS-Twin patch notes

## Changes in this patch
- Added the missing `history.html` page.
- Prediction history is now written to the existing `prediction_records` table and filtered by the authenticated `user_id`.
- Dashboard and history page now read saved records from the database; the result page can recover the latest saved prediction if its session copy is unavailable.
- The assessment form now submits to `/api/predict`, which uses the project's existing profile normalization path before calling the existing prediction function.
- Added session-based CSRF validation for HTML forms and same-origin JavaScript requests.
- Session cookies remain usable for local HTTP development; set `APP_ENV=production` (or `SESSION_COOKIE_SECURE=true`) behind HTTPS to enable Secure cookies.
- Consolidated runtime dependencies into `requirements.txt` and added `.gitignore` protections for secrets, local DBs and generated files.

## Intentionally unchanged
- `ml/model/pcos_random_forest.pkl`
- Model training scripts, dataset files, metrics, feature definitions and prediction algorithm.
- Existing database file and all stored data.
- Existing visual design except for the new history page, which uses the existing base template and palette.

## Important
The existing `prediction_records` table is created by the app's existing `db.create_all()` call. This patch does not delete or reset the database. Old session-only history cannot be reconstructed if it has already expired; new assessments are persisted going forward.

Runtime verification requires installing the packages in `requirements.txt` in the target environment and testing with the user's configured `.env` and email settings.
