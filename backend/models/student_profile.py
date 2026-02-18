from datetime import datetime

from models import db


class StudentProfile(db.Model):
    __tablename__ = "student_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    name = db.Column(db.String(150), nullable=False)
    branch = db.Column(db.String(100), default="")
    cgpa = db.Column(db.Float, default=0.0)
    year = db.Column(db.Integer, default=1)
    phone = db.Column(db.String(15), default="")
    resume_path = db.Column(db.String(300), default="")
    is_blacklisted = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    applications = db.relationship("Application", backref="student", lazy=True)

    def to_map(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "name": self.name,
            "branch": self.branch,
            "cgpa": self.cgpa,
            "year": self.year,
            "phone": self.phone,
            "resume_path": self.resume_path,
            "is_blacklisted": self.is_blacklisted,
            "created_at": self.created_at.isoformat(),
        }
