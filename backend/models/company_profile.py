from datetime import datetime

from models import db


class CompanyProfile(db.Model):
    __tablename__ = "company_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    company_name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default="")
    hr_contact = db.Column(db.String(120), default="")
    website = db.Column(db.String(200), default="")
    industry = db.Column(db.String(100), default="")
    approval_status = db.Column(db.String(20), default="pending")
    is_blacklisted = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    placement_drives = db.relationship("PlacementDrive", backref="company", lazy=True)

    def to_map(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "company_name": self.company_name,
            "description": self.description,
            "hr_contact": self.hr_contact,
            "website": self.website,
            "industry": self.industry,
            "approval_status": self.approval_status,
            "is_blacklisted": self.is_blacklisted,
            "created_at": self.created_at.isoformat(),
        }
