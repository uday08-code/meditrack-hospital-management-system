"""
Task 8: Admin Dashboard — home, view all users, view hospital staff list, view patient list.
Task 9: Department — record, add/edit, view, list.
Task 10: Hospital & Staff Management — hospital record, add/edit staff with department, assign to hospital, activate/deactivate.
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required
from extensions import db
from models import User, Staff, Patient, Hospital, Department
from models.staff import STAFF_TYPES
from utils.decorators import admin_required

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/")
@login_required
@admin_required
def dashboard():
    """Admin home page."""
    user_count = User.query.count()
    staff_count = Staff.query.count()
    patient_count = Patient.query.count()
    hospital_count = Hospital.query.count()
    department_count = Department.query.count()
    return render_template(
        "admin/dashboard.html",
        user_count=user_count,
        staff_count=staff_count,
        patient_count=patient_count,
        hospital_count=hospital_count,
        department_count=department_count,
    )


@admin_bp.route("/users")
@login_required
@admin_required
def users():
    """View all users."""
    users_list = User.query.order_by(User.created_at.desc()).all()
    return render_template("admin/users.html", users_list=users_list)


@admin_bp.route("/staff")
@login_required
@admin_required
def staff_list():
    """View hospital staff list."""
    staff_list_ = (
        Staff.query
        .order_by(Staff.created_at.desc())
        .all()
    )
    return render_template("admin/staff_list.html", staff_list=staff_list_)


@admin_bp.route("/patients")
@login_required
@admin_required
def patients():
    """View patient list."""
    patients_list = Patient.query.order_by(Patient.created_at.desc()).all()
    return render_template("admin/patients.html", patients_list=patients_list)


# Task 9: Department
@admin_bp.route("/departments")
@login_required
@admin_required
def departments_list():
    """View department list."""
    departments = Department.query.order_by(Department.name.asc()).all()
    return render_template("admin/departments.html", departments=departments)


@admin_bp.route("/departments/add", methods=["GET", "POST"])
@login_required
@admin_required
def department_add():
    """Add new department."""
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        description = (request.form.get("description") or "").strip()

        errors = []
        if not name:
            errors.append("Department name is required.")
        if len(name) > 120:
            errors.append("Department name must be at most 120 characters.")
        if description and len(description) > 500:
            errors.append("Description must be at most 500 characters.")

        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template("admin/department_form.html", department=None)

        existing = Department.query.filter_by(name=name).first()
        if existing:
            flash("A department with this name already exists.", "danger")
            return render_template("admin/department_form.html", department=None)

        dept = Department(name=name, description=description or None, is_active=True)
        db.session.add(dept)
        db.session.commit()
        flash("Department added successfully.", "success")
        return redirect(url_for("admin.department_view", id=dept.id))

    return render_template("admin/department_form.html", department=None)


@admin_bp.route("/departments/<int:id>")
@login_required
@admin_required
def department_view(id):
    """View single department."""
    department = Department.query.get_or_404(id)
    staff_in_dept = Staff.query.filter_by(department_id=id).order_by(Staff.name).all()
    return render_template(
        "admin/department_view.html",
        department=department,
        staff_in_dept=staff_in_dept,
    )


@admin_bp.route("/departments/<int:id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def department_edit(id):
    """Edit department."""
    department = Department.query.get_or_404(id)
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        description = (request.form.get("description") or "").strip()
        is_active = request.form.get("is_active") == "on"

        errors = []
        if not name:
            errors.append("Department name is required.")
        if len(name) > 120:
            errors.append("Department name must be at most 120 characters.")
        if description and len(description) > 500:
            errors.append("Description must be at most 500 characters.")

        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template("admin/department_form.html", department=department)

        existing = Department.query.filter(Department.name == name, Department.id != id).first()
        if existing:
            flash("A department with this name already exists.", "danger")
            return render_template("admin/department_form.html", department=department)

        department.name = name
        department.description = description or None
        department.is_active = is_active
        db.session.commit()
        flash("Department updated successfully.", "success")
        return redirect(url_for("admin.department_view", id=department.id))

    return render_template("admin/department_form.html", department=department)


# Task 10: Hospital & Staff Management
@admin_bp.route("/hospital")
@login_required
@admin_required
def hospitals_list():
    """View hospital(s) - only one hospital allowed."""
    hospitals = Hospital.query.order_by(Hospital.name.asc()).all()
    return render_template("admin/hospitals.html", hospitals=hospitals)


@admin_bp.route("/hospitals/add", methods=["GET", "POST"])
@login_required
@admin_required
def hospital_add():
    """Add hospital - only one hospital allowed."""
    if Hospital.query.count() >= 1:
        flash("Only one hospital is allowed in the system.", "warning")
        return redirect(url_for("admin.hospitals_list"))

    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        address = (request.form.get("address") or "").strip()
        phone = (request.form.get("phone") or "").strip()

        errors = []
        if not name:
            errors.append("Hospital name is required.")
        if len(name) > 200:
            errors.append("Hospital name must be at most 200 characters.")
        if address and len(address) > 500:
            errors.append("Address must be at most 500 characters.")
        if phone and len(phone) > 20:
            errors.append("Phone must be at most 20 characters.")

        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template("admin/hospital_form.html", hospital=None)

        hospital = Hospital(name=name, address=address or None, phone=phone or None, is_active=True)
        db.session.add(hospital)
        db.session.commit()
        flash("Hospital added successfully.", "success")
        return redirect(url_for("admin.hospital_view", id=hospital.id))

    return render_template("admin/hospital_form.html", hospital=None)


@admin_bp.route("/hospitals/<int:id>")
@login_required
@admin_required
def hospital_view(id):
    """View single hospital."""
    hospital = Hospital.query.get_or_404(id)
    staff_at_hospital = Staff.query.filter_by(hospital_id=id).order_by(Staff.name).all()
    return render_template(
        "admin/hospital_view.html",
        hospital=hospital,
        staff_at_hospital=staff_at_hospital,
    )


@admin_bp.route("/hospitals/<int:id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def hospital_edit(id):
    """Edit hospital."""
    hospital = Hospital.query.get_or_404(id)
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        address = (request.form.get("address") or "").strip()
        phone = (request.form.get("phone") or "").strip()
        is_active = request.form.get("is_active") == "on"

        errors = []
        if not name:
            errors.append("Hospital name is required.")
        if len(name) > 200:
            errors.append("Hospital name must be at most 200 characters.")
        if address and len(address) > 500:
            errors.append("Address must be at most 500 characters.")
        if phone and len(phone) > 20:
            errors.append("Phone must be at most 20 characters.")

        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template("admin/hospital_form.html", hospital=hospital)

        hospital.name = name
        hospital.address = address or None
        hospital.phone = phone or None
        hospital.is_active = is_active
        db.session.commit()
        flash("Hospital updated successfully.", "success")
        return redirect(url_for("admin.hospital_view", id=hospital.id))

    return render_template("admin/hospital_form.html", hospital=hospital)


@admin_bp.route("/staff/add", methods=["GET", "POST"])
@login_required
@admin_required
def staff_add():
    """Add hospital staff as user type with email, password. Staff are auto-linked to the single hospital."""
    departments = Department.query.filter_by(is_active=True).order_by(Department.name).all()
    single_hospital = Hospital.query.filter_by(is_active=True).first()

    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        confirm_password = request.form.get("confirm_password") or ""
        name = (request.form.get("name") or "").strip()
        designation = (request.form.get("designation") or "").strip()
        staff_type = request.form.get("staff_type") or None
        department_id_raw = request.form.get("department_id")
        is_active = request.form.get("is_active") == "on"

        department_id = int(department_id_raw) if department_id_raw and department_id_raw != "" else None
        hospital_id = single_hospital.id if single_hospital else None

        errors = []
        if not email:
            errors.append("Email is required.")
        if not password:
            errors.append("Password is required.")
        elif len(password) < 6:
            errors.append("Password must be at least 6 characters.")
        if password != confirm_password:
            errors.append("Passwords do not match.")
        if not name:
            errors.append("Staff name is required.")
        if len(name) > 120:
            errors.append("Staff name must be at most 120 characters.")
        if designation and len(designation) > 100:
            errors.append("Designation must be at most 100 characters.")
        if not staff_type:
            errors.append("Staff type is required.")

        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template(
                "admin/staff_form.html",
                staff=None,
                departments=departments,
                staff_types=STAFF_TYPES,
            )

        if User.query.filter_by(email=email).first():
            flash("An account with this email already exists.", "danger")
            return render_template(
                "admin/staff_form.html",
                staff=None,
                departments=departments,
                staff_types=STAFF_TYPES,
            )

        user = User(email=email, role="staff", is_active=True)
        user.set_password(password)
        db.session.add(user)
        db.session.flush()

        staff = Staff(
            name=name,
            designation=designation or None,
            staff_type=staff_type,
            department_id=department_id,
            hospital_id=hospital_id,
            user_id=user.id,
            is_active=is_active,
        )
        db.session.add(staff)
        db.session.commit()
        flash("Staff added successfully. They can log in with their email and password.", "success")
        return redirect(url_for("admin.staff_view", id=staff.id))

    return render_template(
        "admin/staff_form.html",
        staff=None,
        departments=departments,
        staff_types=STAFF_TYPES,
    )


@admin_bp.route("/staff/<int:id>")
@login_required
@admin_required
def staff_view(id):
    """View single staff."""
    staff = Staff.query.get_or_404(id)
    return render_template("admin/staff_view.html", staff=staff)


@admin_bp.route("/staff/<int:id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def staff_edit(id):
    """Edit staff - department, staff type. Email is view only; password cannot be changed from here."""
    staff = Staff.query.get_or_404(id)
    departments = Department.query.filter_by(is_active=True).order_by(Department.name).all()
    single_hospital = Hospital.query.filter_by(is_active=True).first()
    linked_user_ids = [s.user_id for s in Staff.query.filter(Staff.user_id.isnot(None), Staff.id != id).all()]
    users_without_staff = User.query.filter(User.role == "staff", ~User.id.in_(linked_user_ids or [0])).all()
    if staff.user_id:
        current_user_obj = db.session.get(User, staff.user_id)
        if current_user_obj and current_user_obj.id not in [u.id for u in users_without_staff]:
            users_without_staff = list(users_without_staff) + [current_user_obj]

    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        designation = (request.form.get("designation") or "").strip()
        staff_type = request.form.get("staff_type") or None
        department_id_raw = request.form.get("department_id")
        is_active = request.form.get("is_active") == "on"

        department_id = int(department_id_raw) if department_id_raw and department_id_raw != "" else None
        hospital_id = single_hospital.id if single_hospital else None

        errors = []
        if not name:
            errors.append("Staff name is required.")
        if len(name) > 120:
            errors.append("Staff name must be at most 120 characters.")
        if designation and len(designation) > 100:
            errors.append("Designation must be at most 100 characters.")
        if not staff_type:
            errors.append("Staff type is required.")

        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template(
                "admin/staff_form.html",
                staff=staff,
                departments=departments,
                staff_types=STAFF_TYPES,
            )

        staff.name = name
        staff.designation = designation or None
        staff.staff_type = staff_type
        staff.department_id = department_id
        staff.hospital_id = hospital_id
        staff.is_active = is_active

        db.session.commit()
        flash("Staff updated successfully.", "success")
        return redirect(url_for("admin.staff_view", id=staff.id))

    return render_template(
        "admin/staff_form.html",
        staff=staff,
        departments=departments,
        staff_types=STAFF_TYPES,
    )


@admin_bp.route("/staff/<int:id>/toggle-active", methods=["POST"])
@login_required
@admin_required
def staff_toggle_active(id):
    """Activate or deactivate staff."""
    staff = Staff.query.get_or_404(id)
    staff.is_active = not staff.is_active
    db.session.commit()
    status = "activated" if staff.is_active else "deactivated"
    flash(f"Staff {status} successfully.", "success")
    return redirect(request.referrer or url_for("admin.staff_list"))
