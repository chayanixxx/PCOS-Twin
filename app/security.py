from flask import (
    request,
    session,
    redirect,
    url_for,
    jsonify,
)


def register_auth_guard(app):

    @app.before_request
    def require_login():

        # Public static files
        if request.endpoint == "static":
            return None

        # Public welcome page
        if request.endpoint == "main.index":
            return None

        # Authentication pages
        if request.endpoint and request.endpoint.startswith("auth."):
            return None

        # Health check
        if request.endpoint == "main.health":
            return None

        # Check login
        if not session.get("user_id"):

            # API requests receive JSON instead of an HTML redirect
            if request.path.startswith("/api/"):
                return jsonify({
                    "success": False,
                    "error": "Please sign in first.",
                    "login_required": True
                }), 401

            return redirect(url_for("auth.login"))

        return None