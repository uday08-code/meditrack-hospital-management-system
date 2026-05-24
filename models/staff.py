from datetime import datetime

from extensions import db

# Staff type choices: value stored in DB -> display label
STAFF_TYPES = [
    ("doctor", "Doctor"),
    ("nurse", "Nurse"),
    ("lab_technician", "Lab Technician"),
]


class Staff(db.Model):
    __tablename__ = "staff"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True, unique=True)  # optional link to User
    hospital_id = db.Column(db.Integer, db.ForeignKey("hospitals.id"), nullable=True)  # assigned by admin
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id"), nullable=True)  # Commit 10 | Task 10
    name = db.Column(db.String(120), nullable=False)
    designation = db.Column(db.String(100), nullable=True)  # e.g. Cardiologist, Senior Nurse
    staff_type = db.Column(db.String(30), nullable=True)  # doctor | nurse | lab_technician
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    appointments = db.relationship("Appointment", backref="staff", lazy="dynamic")
    health_records_created = db.relationship("HealthRecord", backref="staff", lazy="dynamic")

    @property
    def staff_type_display(self):
        """Human-readable staff type for display (e.g. Doctor, Nurse, Lab Technician)."""
        for value, label in STAFF_TYPES:
            if self.staff_type == value:
                return label
        return self.staff_type or "—"

    def __repr__(self):
        return f"<Staff {self.name} @ hospital {self.hospital_id}>"
