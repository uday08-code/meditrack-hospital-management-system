"""
Task 11: Staff Dashboard — staff home, view assigned hospital, view patient list, view appointments.
Task 12: Patient Health Records — create record, diagnosis, prescription, visit date, file uploads, view previous.
"""
import os
import uuid
from datetime import datetime
from flask import Blueprint, render_template, flash, redirect, url_for, request, current_app, send_file
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from extensions import db
from models import Staff, Patient, Appointment, HealthRecord, RecordAttachment

from utils.decorators import staff_required

ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "gif", "webp"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB


def _allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def _save_attachments(files, health_record_id):
    """Save uploaded files and create RecordAttachment records."""
    upload_folder = current_app.config["UPLOAD_FOLDER"]
    saved = []
    for f in files:
        if not f or not f.filename:
            continue
        if not _allowed_file(f.filename):
            continue
        ext = f.filename.rsplit(".", 1)[1].lower()
        stored = f"{uuid.uuid4().hex}.{ext}"
        path = os.path.join(upload_folder, stored)
        try:
            f.save(path)
            att = RecordAttachment(
                health_record_id=health_record_id,
                original_filename=secure_filename(f.filename)[:255],
                stored_filename=stored,
                content_type=f.content_type or None,
            )
            db.session.add(att)
            saved.append(att)
        except (IOError, OSError):
            pass
    return saved

staff_bp = Blueprint("staff", __name__)


def get_current_staff():
    """Get Staff profile for logged-in staff user. Returns None if not linked."""
    return Staff.query.filter_by(user_id=current_user.id).first()


@staff_bp.route("/")
@login_required
@staff_required
def dashboard():
    """Staff home page."""
    staff = get_current_staff()
    if not staff:
        flash("Your account is not linked to a staff profile. Contact admin.", "warning")
        return render_template("staff/dashboard.html", staff=None, hospital=None, appointments=[], patient_count=0)

    hospital = staff.hospital
    appointments = staff.appointments.order_by(Appointment.appointment_date.desc()).limit(10).all()
    patient_ids = {a.patient_id for a in staff.appointments.all()}
    patient_count = len(patient_ids)

    return render_template(
        "staff/dashboard.html",
        staff=staff,
        hospital=hospital,
        appointments=appointments,
        patient_count=patient_count,
    )


@staff_bp.route("/hospital")
@login_required
@staff_required
def hospital():
    """View assigned hospital."""
    staff = get_current_staff()
    if not staff:
        flash("Your account is not linked to a staff profile. Contact admin.", "warning")
        return redirect(url_for("staff.dashboard"))

    hospital = staff.hospital
    if not hospital:
        flash("No hospital is assigned to your staff profile.", "info")
        return redirect(url_for("staff.dashboard"))

    return render_template("staff/hospital.html", staff=staff, hospital=hospital)


@staff_bp.route("/patients")
@login_required
@staff_required
def patients():
    """View patient list (patients with appointments with this staff)."""
    staff = get_current_staff()
    if not staff:
        flash("Your account is not linked to a staff profile. Contact admin.", "warning")
        return redirect(url_for("staff.dashboard"))

    patient_ids = list({a.patient_id for a in staff.appointments.all()})
    patients_list = Patient.query.filter(Patient.id.in_(patient_ids)).order_by(Patient.name).all() if patient_ids else []

    return render_template("staff/patients.html", staff=staff, patients_list=patients_list)


@staff_bp.route("/appointments")
@login_required
@staff_required
def appointments():
    """View appointments."""
    staff = get_current_staff()
    if not staff:
        flash("Your account is not linked to a staff profile. Contact admin.", "warning")
        return redirect(url_for("staff.dashboard"))

    appointments_list = staff.appointments.order_by(Appointment.appointment_date.desc()).all()
    return render_template(
        "staff/appointments.html",
        staff=staff,
        appointments_list=appointments_list,
        statuses=["scheduled", "completed", "noshow", "cancelled"],
    )


@staff_bp.route("/appointments/<int:id>/status", methods=["POST"])
@login_required
@staff_required
def appointment_update_status(id):
    """Change appointment status — only for appointments linked to this staff."""
    staff = get_current_staff()
    if not staff:
        flash("Your account is not linked to a staff profile.", "warning")
        return redirect(url_for("staff.dashboard"))

    appointment = Appointment.query.get_or_404(id)
    if appointment.staff_id != staff.id:
        flash("You do not have permission to change this appointment's status.", "danger")
        return redirect(url_for("staff.appointments"))

    if appointment.status in ("completed", "cancelled"):
        flash("No further status changes allowed for completed or cancelled appointments.", "warning")
        return redirect(url_for("staff.appointments"))

    APPOINTMENT_STATUSES = ["scheduled", "completed", "noshow", "cancelled"]
    new_status = (request.form.get("status") or "").strip().lower()
    if new_status not in APPOINTMENT_STATUSES:
        flash("Invalid status.", "danger")
        return redirect(url_for("staff.appointments"))

    appointment.status = new_status
    db.session.commit()
    flash("Appointment status updated.", "success")
    return redirect(url_for("staff.appointments"))


# Task 12: Patient Health Records
def _get_staff_assigned_patients(staff):
    """Patients with appointments with this staff."""
    patient_ids = list({a.patient_id for a in staff.appointments.all()})
    return Patient.query.filter(Patient.id.in_(patient_ids)).order_by(Patient.name).all() if patient_ids else []


@staff_bp.route("/records")
@login_required
@staff_required
def records():
    """View previous health records (for staff's assigned patients)."""
    staff = get_current_staff()
    if not staff:
        flash("Your account is not linked to a staff profile. Contact admin.", "warning")
        return redirect(url_for("staff.dashboard"))

    records_list = (
        HealthRecord.query.filter(HealthRecord.staff_id == staff.id)
        .order_by(HealthRecord.visit_date.desc(), HealthRecord.created_at.desc())
        .all()
    )
    return render_template("staff/records.html", staff=staff, records_list=records_list)


@staff_bp.route("/records/add", methods=["GET", "POST"])
@login_required
@staff_required
def record_add():
    """Create patient health record with diagnosis, prescription, visit date."""
    staff = get_current_staff()
    if not staff:
        flash("Your account is not linked to a staff profile. Contact admin.", "warning")
        return redirect(url_for("staff.dashboard"))

    assigned_patients = _get_staff_assigned_patients(staff)

    if request.method == "POST":
        patient_id_raw = request.form.get("patient_id")
        visit_date_str = (request.form.get("visit_date") or "").strip()
        diagnosis = (request.form.get("diagnosis") or "").strip()
        prescription = (request.form.get("prescription") or "").strip()
        notes = (request.form.get("notes") or "").strip()

        errors = []
        patient_id = None
        if not patient_id_raw or patient_id_raw == "":
            errors.append("Patient is required.")
        else:
            try:
                patient_id = int(patient_id_raw)
                if patient_id not in [p.id for p in assigned_patients]:
                    errors.append("Invalid patient selection.")
                    patient_id = None
            except ValueError:
                errors.append("Invalid patient selection.")
        if not visit_date_str:
            errors.append("Visit date is required.")

        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template(
                "staff/record_form.html",
                staff=staff,
                assigned_patients=assigned_patients,
            )

        try:
            visit_date = datetime.strptime(visit_date_str, "%Y-%m-%d").date()
        except ValueError:
            flash("Invalid visit date format.", "danger")
            return render_template(
                "staff/record_form.html",
                staff=staff,
                assigned_patients=assigned_patients,
            )

        record = HealthRecord(
            patient_id=patient_id,
            staff_id=staff.id,
            visit_date=visit_date,
            diagnosis=diagnosis or None,
            prescription=prescription or None,
            notes=notes or None,
        )
        db.session.add(record)
        db.session.flush()

        files = [f for f in request.files.getlist("diagnosis_files") if f and f.filename]
        _save_attachments(files, record.id)

        db.session.commit()
        flash("Health record created successfully.", "success")
        return redirect(url_for("staff.record_view", id=record.id))

    return render_template(
        "staff/record_form.html",
        staff=staff,
        assigned_patients=assigned_patients,
    )


@staff_bp.route("/records/<int:id>/edit", methods=["GET", "POST"])
@login_required
@staff_required
def record_edit(id):
    """Edit health record (staff must own it)."""
    staff = get_current_staff()
    if not staff:
        flash("Your account is not linked to a staff profile. Contact admin.", "warning")
        return redirect(url_for("staff.dashboard"))

    record = HealthRecord.query.get_or_404(id)
    if record.staff_id != staff.id:
        flash("You do not have permission to edit this record.", "danger")
        return redirect(url_for("staff.records"))

    assigned_patients = _get_staff_assigned_patients(staff)
    if record.patient and record.patient not in assigned_patients:
        assigned_patients = list(assigned_patients) + [record.patient]

    if request.method == "POST":
        patient_id_raw = request.form.get("patient_id")
        visit_date_str = (request.form.get("visit_date") or "").strip()
        diagnosis = (request.form.get("diagnosis") or "").strip()
        prescription = (request.form.get("prescription") or "").strip()
        notes = (request.form.get("notes") or "").strip()

        errors = []
        patient_id = None
        if not patient_id_raw or patient_id_raw == "":
            errors.append("Patient is required.")
        else:
            try:
                patient_id = int(patient_id_raw)
                if patient_id not in [p.id for p in assigned_patients]:
                    errors.append("Invalid patient selection.")
                    patient_id = None
            except ValueError:
                errors.append("Invalid patient selection.")
        if not visit_date_str:
            errors.append("Visit date is required.")

        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template(
                "staff/record_form.html",
                staff=staff,
                assigned_patients=assigned_patients,
                record=record,
            )

        try:
            visit_date = datetime.strptime(visit_date_str, "%Y-%m-%d").date()
        except ValueError:
            flash("Invalid visit date format.", "danger")
            return render_template(
                "staff/record_form.html",
                staff=staff,
                assigned_patients=assigned_patients,
                record=record,
            )

        record.patient_id = patient_id
        record.visit_date = visit_date
        record.diagnosis = diagnosis or None
        record.prescription = prescription or None
        record.notes = notes or None

        files = [f for f in request.files.getlist("diagnosis_files") if f and f.filename]
        _save_attachments(files, record.id)

        db.session.commit()
        flash("Health record updated successfully.", "success")
        return redirect(url_for("staff.record_view", id=record.id))

    return render_template(
        "staff/record_form.html",
        staff=staff,
        assigned_patients=assigned_patients,
        record=record,
    )


@staff_bp.route("/records/<int:id>")
@login_required
@staff_required
def record_view(id):
    """View single health record (staff must own it)."""
    staff = get_current_staff()
    if not staff:
        flash("Your account is not linked to a staff profile. Contact admin.", "warning")
        return redirect(url_for("staff.dashboard"))

    record = HealthRecord.query.get_or_404(id)
    if record.staff_id != staff.id:
        flash("You do not have permission to view this record.", "danger")
        return redirect(url_for("staff.records"))

    return render_template("staff/record_view.html", staff=staff, record=record)


@staff_bp.route("/records/attachment/<int:id>/preview")
@login_required
@staff_required
def attachment_preview(id):
    """Preview or download diagnosis attachment (staff must own the record)."""
    staff = get_current_staff()
    if not staff:
        flash("Your account is not linked to a staff profile.", "warning")
        return redirect(url_for("staff.dashboard"))

    att = RecordAttachment.query.get_or_404(id)
    if att.health_record.staff_id != staff.id:
        flash("You do not have permission to view this attachment.", "danger")
        return redirect(url_for("staff.records"))

    path = os.path.join(current_app.config["UPLOAD_FOLDER"], att.stored_filename)
    if not os.path.isfile(path):
        flash("File not found.", "danger")
        return redirect(url_for("staff.records"))

    return send_file(
        path,
        mimetype=att.content_type or "application/octet-stream",
        as_attachment=False,
        download_name=att.original_filename,
    )
