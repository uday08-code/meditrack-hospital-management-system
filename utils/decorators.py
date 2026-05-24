from functools import wraps
from flask import redirect, url_for, flash
from flask_login import current_user


def role_required(*roles):
    """Restrict route to given roles. Redirect others to login or access_denied."""
    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                flash("Please log in to access this page.", "warning")
                return redirect(url_for("auth.login"))
            if current_user.role not in roles:
                flash("You do not have permission to access this page.", "danger")
                return redirect(url_for("access_denied"))
            return f(*args, **kwargs)
        return wrapped
    return decorator


def admin_required(f):
    return role_required("admin")(f)


def staff_required(f):
    return role_required("staff")(f)


def patient_required(f):
    return role_required("patient")(f)
