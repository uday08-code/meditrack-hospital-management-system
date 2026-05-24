from datetime import datetime

from extensions import db


class Hospital(db.Model):
    __tablename__ = "hospitals"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    address = db.Column(db.String(500), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    staff_assignments = db.relationship("Staff", backref="hospital", lazy="dynamic")
    appointments = db.relationship("Appointment", backref="hospital", lazy="dynamic")

    def __repr__(self):
        return f"<Hospital {self.name}>"
