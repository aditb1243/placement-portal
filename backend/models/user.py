from datetime import datetime

from werkzeug.security import check_password_hash, generate_password_hash

from models import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    company_profile = db.relationship(
        "CompanyProfile", backref="user", uselist=False, lazy=True
    )
    student_profile = db.relationship(
        "StudentProfile", backref="user", uselist=False, lazy=True
    )

    def set_password(self, raw):
        self.password_hash = generate_password_hash(raw)

    def verify_password(self, raw):
        return check_password_hash(self.password_hash, raw)

    def to_map(self):
        return {
            "id": self.id,
            "email": self.email,
            "role": self.role,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat(),
        }
