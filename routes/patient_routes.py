"""
Task 12: Patient Health Records — patient view own health records and preview attachments.
Task 13: Patient Dashboard — home, profile, hospital info, assigned doctor/staff.
Task 14: Appointment Booking — book by department or doctor; status display; history; staff updates status.
Task 15: Patient Appointments — appointment block on home; upcoming; filter by status; book new by department or doctor.
"""
import os
from datetime import datetime
from flask import Blueprint, render_template, flash, redirect, url_for, request, current_app, send_file
from flask_login import login_required, current_user
from extensions import db

from models import Patient, HealthRecord, RecordAttachment, Hospital, Appointment, Staff, Department
from utils.decorators import patient_required

APPOINTMENT_STATUSES = ["scheduled", "completed", "noshow", "cancelled"]

patient_bp = Blueprint("patient", __name__)


def get_current_patient():
    """Get Patient profile for logged-in patient user. Returns None if not linked."""
    return Patient.query.filter_by(user_id=current_user.id).first()


@patient_bp.route("/records")
@login_required
@patient_required
def records():
    """View own health records."""
    patient = get_current_patient()
    if not patient:
        flash("Your account is not linked to a patient profile.", "warning")
        return render_template("patient/records.html", patient=None, records_list=[])

    records_list = (
        HealthRecord.query.filter_by(patient_id=patient.id)
        .order_by(HealthRecord.visit_date.desc(), HealthRecord.created_at.desc())
        .all()
    )
    return render_template("patient/records.html", patient=patient, records_list=records_list)


@patient_bp.route("/records/<int:id>")
@login_required
@patient_required
def record_view(id):
    """View single own health record."""
    patient = get_current_patient()
    if not patient:
        flash("Your account is not linked to a patient profile.", "warning")
        return redirect(url_for("patient.records"))

    record = HealthRecord.query.get_or_404(id)
    if record.patient_id != patient.id:
        flash("You do not have permission to view this record.", "danger")
        return redirect(url_for("patient.records"))

    return render_template("patient/record_view.html", patient=patient, record=record)


@patient_bp.route("/records/attachment/<int:id>/preview")
@login_required
@patient_required
def attachment_preview(id):
    """Preview or download diagnosis attachment (patient must own the record)."""
    patient = get_current_patient()
    if not patient:
        flash("Your account is not linked to a patient profile.", "warning")
        return redirect(url_for("patient.records"))

    att = RecordAttachment.query.get_or_404(id)
    if att.health_record.patient_id != patient.id:
        flash("You do not have permission to view this attachment.", "danger")
        return redirect(url_for("patient.records"))

    path = os.path.join(current_app.config["UPLOAD_FOLDER"], att.stored_filename)
    if not os.path.isfile(path):
        flash("File not found.", "danger")
        return redirect(url_for("patient.records"))

    return send_file(
        path,
        mimetype=att.content_type or "application/octet-stream",
        as_attachment=False,
        download_name=att.original_filename,
    )


@patient_bp.route("/")
@login_required
@patient_required
def dashboard():
    """Patient home page with overview, appointment block, and quick links."""
    patient = get_current_patient()
    if not patient:
        flash("Your account is not linked to a patient profile.", "warning")
        return render_template("patient/dashboard.html", patient=None, hospital=None, staff_list=[], records_count=0, upcoming_appointments=[])

    hospital = Hospital.query.filter_by(is_active=True).first()
    staff_ids = list({a.staff_id for a in patient.appointments.all()})
    staff_list = Staff.query.filter(Staff.id.in_(staff_ids)).order_by(Staff.name).all() if staff_ids else []
    records_count = patient.health_records.count()

    now = datetime.utcnow()
    upcoming_appointments = (
        Appointment.query.filter(
            Appointment.patient_id == patient.id,
            Appointment.appointment_date >= now,
            Appointment.status == "scheduled",
        )
        .order_by(Appointment.appointment_date.asc())
        .limit(5)
        .all()
    )

    return render_template(
        "patient/dashboard.html",
        patient=patient,
        hospital=hospital,
        staff_list=staff_list,
        records_count=records_count,
        upcoming_appointments=upcoming_appointments,
    )


@patient_bp.route("/profile")
@login_required
@patient_required
def profile():
    """View profile details."""
    patient = get_current_patient()
    if not patient:
        flash("Your account is not linked to a patient profile.", "warning")
        return redirect(url_for("patient.dashboard"))

    return render_template("patient/profile.html", patient=patient)


@patient_bp.route("/profile/edit", methods=["GET", "POST"])
@login_required
@patient_required
def profile_edit():
    """Update profile (name, phone, DOB, address). Email cannot be changed."""
    patient = get_current_patient()
    if not patient:
        flash("Your account is not linked to a patient profile.", "warning")
        return redirect(url_for("patient.dashboard"))

    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        phone = (request.form.get("phone") or "").strip()
        dob_str = (request.form.get("date_of_birth") or "").strip()
        address = (request.form.get("address") or "").strip()

        errors = []
        if not name:
            errors.append("Name is required.")
        if len(name) > 120:
            errors.append("Name must be at most 120 characters.")
        if phone and len(phone) > 20:
            errors.append("Phone must be at most 20 characters.")
        if address and len(address) > 500:
            errors.append("Address must be at most 500 characters.")

        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template("patient/profile_edit.html", patient=patient)

        date_of_birth = None
        if dob_str:
            try:
                date_of_birth = datetime.strptime(dob_str, "%Y-%m-%d").date()
            except ValueError:
                flash("Invalid date of birth format.", "danger")
                return render_template("patient/profile_edit.html", patient=patient)

        patient.name = name
        patient.phone = phone or None
        patient.date_of_birth = date_of_birth
        patient.address = address or None
        db.session.commit()
        flash("Profile updated successfully.", "success")
        return redirect(url_for("patient.profile"))

    return render_template("patient/profile_edit.html", patient=patient)


@patient_bp.route("/hospital")
@login_required
@patient_required
def hospital():
    """View hospital information."""
    patient = get_current_patient()
    if not patient:
        flash("Your account is not linked to a patient profile.", "warning")
        return redirect(url_for("patient.dashboard"))

    hospital = Hospital.query.filter_by(is_active=True).first()
    if not hospital:
        flash("No hospital information available.", "info")
        return redirect(url_for("patient.dashboard"))

    return render_template("patient/hospital.html", patient=patient, hospital=hospital)


@patient_bp.route("/staff")
@login_required
@patient_required
def staff():
    """View assigned doctor/staff (staff from appointments)."""
    patient = get_current_patient()
    if not patient:
        flash("Your account is not linked to a patient profile.", "warning")
        return redirect(url_for("patient.dashboard"))

    staff_ids = list({a.staff_id for a in patient.appointments.all()})
    staff_list = Staff.query.filter(Staff.id.in_(staff_ids)).order_by(Staff.name).all() if staff_ids else []

    return render_template("patient/staff.html", patient=patient, staff_list=staff_list)


@patient_bp.route("/appointments")
@login_required
@patient_required
def appointments():
    """View appointment history with filter by status, upcoming view."""
    patient = get_current_patient()
    if not patient:
        flash("Your account is not linked to a patient profile.", "warning")
        return redirect(url_for("patient.dashboard"))

    status_filter = request.args.get("status", "").strip().lower()
    upcoming_filter = request.args.get("upcoming", "").strip().lower() == "1"

    q = Appointment.query.filter(Appointment.patient_id == patient.id)

    if upcoming_filter:
        q = q.filter(
            Appointment.appointment_date >= datetime.utcnow(),
            Appointment.status == "scheduled",
        ).order_by(Appointment.appointment_date.asc())
    else:
        if status_filter and status_filter in APPOINTMENT_STATUSES:
            q = q.filter(Appointment.status == status_filter)
        q = q.order_by(Appointment.appointment_date.desc())

    appointments_list = q.all()

    return render_template(
        "patient/appointments.html",
        patient=patient,
        appointments_list=appointments_list,
        status_filter=status_filter,
        upcoming_filter=upcoming_filter,
        statuses=APPOINTMENT_STATUSES,
    )


@patient_bp.route("/appointments/add", methods=["GET", "POST"])
@login_required
@patient_required
def appointment_add():
    """Book appointment — select department or doctor, datetime."""
    patient = get_current_patient()
    if not patient:
        flash("Your account is not linked to a patient profile.", "warning")
        return redirect(url_for("patient.dashboard"))

    departments = Department.query.filter_by(is_active=True).order_by(Department.name).all()
    all_staff = Staff.query.filter_by(is_active=True).order_by(Staff.name).all()

    if request.method == "POST":
        staff_id_raw = request.form.get("staff_id")
        datetime_str = (request.form.get("appointment_datetime") or "").strip()
        notes = (request.form.get("notes") or "").strip()

        errors = []
        if not staff_id_raw or staff_id_raw == "":
            errors.append("Please select a doctor/staff.")
        else:
            try:
                staff_id = int(staff_id_raw)
                if staff_id not in [s.id for s in all_staff]:
                    errors.append("Invalid doctor/staff selection.")
            except ValueError:
                staff_id = None
                errors.append("Invalid doctor/staff selection.")
        if not datetime_str:
            errors.append("Appointment date and time is required.")

        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template(
                "patient/appointment_form.html",
                patient=patient,
                departments=departments,
                staff_list=all_staff,
                now=datetime.utcnow(),
            )

        try:
            appointment_datetime = datetime.strptime(datetime_str, "%Y-%m-%dT%H:%M")
        except ValueError:
            try:
                appointment_datetime = datetime.strptime(datetime_str, "%Y-%m-%d %H:%M")
            except ValueError:
                flash("Invalid date/time format.", "danger")
                return render_template(
                    "patient/appointment_form.html",
                    patient=patient,
                    departments=departments,
                    staff_list=all_staff,
                    now=datetime.utcnow(),
                )

        hospital = Hospital.query.filter_by(is_active=True).first()
        if not hospital:
            flash("No hospital available. Contact admin.", "danger")
            return redirect(url_for("patient.appointments"))

        appointment = Appointment(
            patient_id=patient.id,
            staff_id=staff_id,
            hospital_id=hospital.id,
            appointment_date=appointment_datetime,
            status="scheduled",
            notes=notes or None,
        )
        db.session.add(appointment)
        db.session.commit()
        flash("Appointment booked successfully.", "success")
        return redirect(url_for("patient.appointments"))

    return render_template(
        "patient/appointment_form.html",
        patient=patient,
        departments=departments,
        staff_list=all_staff,
        now=datetime.utcnow(),
    )


@patient_bp.route("/appointments/<int:id>/edit", methods=["GET", "POST"])
@login_required
@patient_required
def appointment_edit(id):
    """Edit appointment — date, time, staff. Status can only be set to cancelled when not completed."""
    patient = get_current_patient()
    if not patient:
        flash("Your account is not linked to a patient profile.", "warning")
        return redirect(url_for("patient.dashboard"))

    appointment = Appointment.query.get_or_404(id)
    if appointment.patient_id != patient.id:
        flash("You do not have permission to edit this appointment.", "danger")
        return redirect(url_for("patient.appointments"))

    can_edit = appointment.status != "completed"
    can_cancel = can_edit

    if request.method == "GET" and not can_edit:
        flash("Completed appointments cannot be edited.", "warning")
        return redirect(url_for("patient.appointments"))

    departments = Department.query.filter_by(is_active=True).order_by(Department.name).all()
    all_staff = Staff.query.filter_by(is_active=True).order_by(Staff.name).all()

    if request.method == "POST":
        if not can_edit:
            flash("Completed appointments cannot be edited.", "danger")
            return redirect(url_for("patient.appointments"))

        staff_id_raw = request.form.get("staff_id")
        datetime_str = (request.form.get("appointment_datetime") or "").strip()
        notes = (request.form.get("notes") or "").strip()
        cancel_checked = request.form.get("cancel_appointment") == "1"

        errors = []
        if not staff_id_raw or staff_id_raw == "":
            errors.append("Please select a doctor/staff.")
        else:
            try:
                staff_id = int(staff_id_raw)
                if staff_id not in [s.id for s in all_staff]:
                    errors.append("Invalid doctor/staff selection.")
            except ValueError:
                staff_id = appointment.staff_id
                errors.append("Invalid doctor/staff selection.")
        if not datetime_str:
            errors.append("Appointment date and time is required.")

        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template(
                "appointment_edit.html",
                appointment=appointment,
                departments=departments,
                staff_list=all_staff,
                now=datetime.utcnow(),
                form_action=url_for("patient.appointment_edit", id=appointment.id),
                back_url=url_for("patient.appointments"),
                can_edit=can_edit,
                can_cancel=can_cancel,
            )

        try:
            appointment_datetime = datetime.strptime(datetime_str, "%Y-%m-%dT%H:%M")
        except ValueError:
            try:
                appointment_datetime = datetime.strptime(datetime_str, "%Y-%m-%d %H:%M")
            except ValueError:
                flash("Invalid date/time format.", "danger")
                return render_template(
                    "appointment_edit.html",
                    appointment=appointment,
                    departments=departments,
                    staff_list=all_staff,
                    now=datetime.utcnow(),
                    form_action=url_for("patient.appointment_edit", id=appointment.id),
                    back_url=url_for("patient.appointments"),
                    can_edit=can_edit,
                    can_cancel=can_cancel,
                )

        appointment.staff_id = staff_id
        appointment.appointment_date = appointment_datetime
        appointment.notes = notes or None
        if can_cancel and cancel_checked:
            appointment.status = "cancelled"
        elif can_cancel and not cancel_checked and appointment.status == "cancelled":
            appointment.status = "scheduled"

        db.session.commit()
        flash("Appointment updated successfully.", "success")
        return redirect(url_for("patient.appointments"))

    return render_template(
        "appointment_edit.html",
        appointment=appointment,
        departments=departments,
        staff_list=all_staff,
        now=datetime.utcnow(),
        form_action=url_for("patient.appointment_edit", id=appointment.id),
        back_url=url_for("patient.appointments"),
        can_edit=can_edit,
        can_cancel=can_cancel,
    )
