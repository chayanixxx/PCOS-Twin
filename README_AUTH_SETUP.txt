PCOS-Twin OTP foundation (starter patch)

1. Back up your existing PCOS-Twin folder.
2. Copy the files in this patch into the matching locations in your project.
3. Merge requirements-auth.txt into your existing requirements.txt (do not remove existing dependencies).
4. Create a local .env file by copying .env.example.
5. Fill in SECRET_KEY, MAIL_USERNAME and MAIL_PASSWORD locally.
6. Install dependencies: python -m pip install -r requirements.txt
7. This patch is NOT yet wired into app/__init__.py and does not protect existing routes.
   Do not expect /auth/login to work until the app factory registers the auth blueprint
   and initializes the database. That integration is the next step after confirming
   your local environment and mail settings.

Security notes:
- Never share the Google App Password.
- Keep .env out of Git and ZIP uploads.
- OTP is six digits, expires after five minutes, and allows five attempts.
- For production, add server-side OTP rate limiting, CSRF protection, HTTPS,
  secure cookie settings, and a persistent OTP table before public deployment.
