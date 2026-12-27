# PCOS-Twin setup and deployment

## Local setup (Windows PowerShell)
1. Create and activate a virtual environment: `py -m venv .venv` then `.venv\\Scripts\\Activate.ps1`.
2. Install dependencies: `python -m pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and set a long random `SECRET_KEY`. Configure SMTP values for email OTP.
4. Keep the supplied `instance/pcos_twin.db` backed up; the app creates newly added tables on startup.
5. Run: `python run.py`.

## Production
- Use a managed PostgreSQL database and set `DATABASE_URL` to its connection URI.
- Set `COOKIE_SECURE=true` only when HTTPS is enabled.
- Set a unique random `SECRET_KEY`; never commit `.env`.
- Configure SMTP credentials through the hosting platform's secret manager.
- Run with the included Procfile/Gunicorn command.
- Configure backups, monitoring, HTTPS, privacy notice, retention/deletion process and security review before accepting real health data.

## Important
The existing ML and data directories are preserved byte-for-byte in this build. This is a development build and still requires runtime/integration/security testing before public deployment.
