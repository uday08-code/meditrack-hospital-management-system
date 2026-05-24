
from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from extensions import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="patient")  # Commit 2 | Task 2: admin | staff | patient
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Optional: one-to-one link to staff or patient profile
    staff_profile = db.relationship("Staff", backref="user", uselist=False, foreign_keys="Staff.user_id")
    patient_profile = db.relationship("Patient", backref="user", uselist=False, foreign_keys="Patient.user_id")

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def is_admin(self) -> bool:
        return self.role == "admin"

    def is_staff(self) -> bool:
        return self.role == "staff"

    def is_patient(self) -> bool:
        return self.role == "patient"

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"
