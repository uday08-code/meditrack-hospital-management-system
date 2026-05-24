from datetime import datetime

from extensions import db


class RecordAttachment(db.Model):
    __tablename__ = "record_attachments"

    id = db.Column(db.Integer, primary_key=True)
    health_record_id = db.Column(
        db.Integer,
        db.ForeignKey("health_records.id", ondelete="CASCADE"),
        nullable=False,
    )
    original_filename = db.Column(db.String(255), nullable=False)
    stored_filename = db.Column(db.String(255), nullable=False, unique=True)
    content_type = db.Column(db.String(100), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    health_record = db.relationship("HealthRecord", backref=db.backref("attachments", lazy="dynamic", cascade="all, delete-orphan"))

    def __repr__(self):
        return f"<RecordAttachment {self.original_filename}>"
