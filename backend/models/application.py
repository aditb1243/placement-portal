from datetime import datetime

from models import db


class Application(db.Model):
    __tablename__ = "applications"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.Integer, db.ForeignKey("student_profiles.id"), nullable=False
    )
    drive_id = db.Column(
        db.Integer, db.ForeignKey("placement_drives.id"), nullable=False
    )
    application_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default="applied")

    # one student can apply to a drive only once
    __table_args__ = (
        db.UniqueConstraint("student_id", "drive_id", name="uq_student_drive"),
    )

    def to_map(self):
        org_name = ""
        role_title = ""
        applicant_name = ""
        if self.drive:
            role_title = self.drive.job_title
            if self.drive.company:
                org_name = self.drive.company.company_name
        if self.student:
            applicant_name = self.student.name
        return {
            "id": self.id,
            "student_id": self.student_id,
            "drive_id": self.drive_id,
            "student_name": applicant_name,
            "drive_title": role_title,
            "company_name": org_name,
            "application_date": self.application_date.isoformat(),
            "status": self.status,
        }
