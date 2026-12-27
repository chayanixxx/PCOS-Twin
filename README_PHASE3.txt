PCOS-Twin Phase 3: user-owned database schema

This patch adds the following SQLite tables:
- users
- user_profiles
- ruby_settings
- prediction_records
- wellness_entries
- twin_scenarios

All user-owned tables have user_id foreign keys to users.id.
Health inputs and prediction outputs are stored as JSON/numeric fields.
The existing ML model file and routes.py are not changed.

Apply:
1. Stop Flask (Ctrl+C).
2. Back up your current project folder.
3. Copy app/models.py and app/__init__.py from this patch into the same paths in your project.
4. Start Flask: python run.py
5. SQLAlchemy db.create_all() will create missing tables using your configured DATABASE_URL.

Important:
- This does not yet move existing session-based profile/prediction/Ruby/wellness data into these tables.
- Existing routes are intentionally untouched. The next step will update each route to read/write rows filtered by the signed-in user_id.
- SQLite create_all creates missing tables but does not alter existing table columns. If you already created an earlier users table, this schema is compatible with the current User model.
- Never upload or share .env.
