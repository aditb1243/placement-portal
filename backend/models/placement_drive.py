from datetime import datetime

from models import db


class PlacementDrive(db.Model):
    __tablename__ = "placement_drives"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(
        db.Integer, db.ForeignKey("company_profiles.id"), nullable=False
    )
    job_title = db.Column(db.String(200), nullable=False)
    job_description = db.Column(db.Text, default="")
    location = db.Column(db.String(150), default="")
    salary_package = db.Column(db.String(100), default="")
    eligibility_branch = db.Column(db.String(200), default="")
    eligibility_cgpa = db.Column(db.Float, default=0.0)
    eligibility_year = db.Column(db.Integer, default=4)
    application_deadline = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), default="pending")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    applications = db.relationship("Application", backref="drive", lazy=True)

    def to_map(self):
        org_name = ""
        if self.company:
            org_name = self.company.company_name
        return {
            "id": self.id,
            "company_id": self.company_id,
            "company_name": org_name,
            "job_title": self.job_title,
            "job_description": self.job_description,
            "location": self.location,
            "salary_package": self.salary_package,
            "eligibility_branch": self.eligibility_branch,
            "eligibility_cgpa": self.eligibility_cgpa,
            "eligibility_year": self.eligibility_year,
            "application_deadline": self.application_deadline.isoformat(),
            "status": self.status,
            "created_at": self.created_at.isoformat(),
            "application_count": len(self.applications) if self.applications else 0,
        }
