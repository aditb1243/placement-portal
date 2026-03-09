import os
from datetime import datetime, timezone

from flask import Blueprint, current_app, request, send_from_directory
from flask_jwt_extended import get_jwt_identity
from models import db
from models.application import Application
from models.company_profile import CompanyProfile
from models.placement_drive import PlacementDrive
from utils.cache import wipe_cache, wipe_cache_pattern
from utils.helpers import craft_response, restrict_to

employer_routes = Blueprint("company", __name__, url_prefix="/api/company")


@employer_routes.route("/dashboard", methods=["GET"])
@restrict_to("company")
def company_overview():
    uid = int(get_jwt_identity())
    prof = CompanyProfile.query.filter_by(user_id=uid).first()
    if not prof:
        return craft_response(
            False, message="company profile not found", status_code=404
        )

    drives = PlacementDrive.query.filter_by(company_id=prof.id).all()
    total_apps = sum(len(d.applications) for d in drives)

    return craft_response(
        True,
        data={
            "profile": prof.to_map(),
            "total_drives": len(drives),
            "total_applications": total_apps,
            "approved": prof.approval_status == "approved",
        },
    )


# --- profile ---


@employer_routes.route("/profile", methods=["GET"])
@restrict_to("company")
def get_profile():
    uid = int(get_jwt_identity())
    prof = CompanyProfile.query.filter_by(user_id=uid).first()
    if prof is None:
        return craft_response(False, message="profile not found", status_code=404)
    result = prof.to_map()
    result["email"] = prof.user.email
    return craft_response(True, data=result)


@employer_routes.route("/profile", methods=["PUT"])
@restrict_to("company")
def update_profile():
    uid = int(get_jwt_identity())
    prof = CompanyProfile.query.filter_by(user_id=uid).first()
    if prof is None:
        return craft_response(False, message="profile not found", status_code=404)

    payload = request.get_json()
    if not payload:
        return craft_response(False, message="no data provided", status_code=400)

    prof.company_name = payload.get("company_name", prof.company_name)
    prof.description = payload.get("description", prof.description)
    prof.hr_contact = payload.get("hr_contact", prof.hr_contact)
    prof.website = payload.get("website", prof.website)
    prof.industry = payload.get("industry", prof.industry)
    db.session.commit()

    wipe_cache_pattern("company:*")
    return craft_response(True, data=prof.to_map(), message="profile updated")


# --- drives ---


@employer_routes.route("/drives", methods=["GET"])
@restrict_to("company")
def list_drives():
    uid = int(get_jwt_identity())
    prof = CompanyProfile.query.filter_by(user_id=uid).first()
    if prof is None:
        return craft_response(False, message="profile not found", status_code=404)

    rows = PlacementDrive.query.filter_by(company_id=prof.id).all()
    return craft_response(True, data=[d.to_map() for d in rows])


@employer_routes.route("/drives", methods=["POST"])
@restrict_to("company")
def create_drive():
    uid = int(get_jwt_identity())
    prof = CompanyProfile.query.filter_by(user_id=uid).first()
    if prof is None:
        return craft_response(False, message="profile not found", status_code=404)

    if prof.approval_status != "approved":
        return craft_response(
            False, message="company not approved yet", status_code=403
        )

    if prof.is_blacklisted:
        return craft_response(False, message="company is blacklisted", status_code=403)

    body = request.get_json()
    if not body:
        return craft_response(False, message="no data provided", status_code=400)

    title = body.get("job_title", "").strip()
    if not title:
        return craft_response(False, message="job_title required", status_code=400)

    deadline_raw = body.get("application_deadline", "")
    if not deadline_raw:
        return craft_response(
            False, message="application_deadline required", status_code=400
        )

    try:
        
        if isinstance(deadline_raw, str) and deadline_raw.endswith("Z"):
            deadline_raw = deadline_raw[:-1] + "+00:00"
        parsed_deadline = datetime.fromisoformat(deadline_raw)
        if parsed_deadline.tzinfo is not None:
            parsed_deadline = parsed_deadline.astimezone(timezone.utc).replace(
                tzinfo=None
            )
    except (ValueError, TypeError):
        return craft_response(
            False, message="invalid deadline format, use ISO format", status_code=400
        )

    if parsed_deadline <= datetime.utcnow():
        return craft_response(
            False, message="deadline must be in the future", status_code=400
        )

    new_drive = PlacementDrive(
        company_id=prof.id,
        job_title=title,
        job_description=body.get("job_description", ""),
        location=body.get("location", ""),
        salary_package=body.get("salary_package", ""),
        eligibility_branch=body.get("eligibility_branch", ""),
        eligibility_cgpa=float(body.get("eligibility_cgpa", 0)),
        eligibility_year=int(body.get("eligibility_year", 4)),
        application_deadline=parsed_deadline,
    )
    db.session.add(new_drive)
    db.session.commit()

    wipe_cache("admin:dashboard")
    return craft_response(
        True,
        data=new_drive.to_map(),
        message="drive created, pending admin approval",
        status_code=201,
    )


@employer_routes.route("/drives/<int:did>", methods=["PUT"])
@restrict_to("company")
def update_drive(did):
    uid = int(get_jwt_identity())
    prof = CompanyProfile.query.filter_by(user_id=uid).first()
    if prof is None:
        return craft_response(False, message="profile not found", status_code=404)

    drive = db.session.get(PlacementDrive, did)
    if not drive or drive.company_id != prof.id:
        return craft_response(False, message="drive not found", status_code=404)

    body = request.get_json()
    if not body:
        return craft_response(False, message="no data provided", status_code=400)

    drive.job_title = body.get("job_title", drive.job_title)
    drive.job_description = body.get("job_description", drive.job_description)
    drive.location = body.get("location", drive.location)
    drive.salary_package = body.get("salary_package", drive.salary_package)
    drive.eligibility_branch = body.get("eligibility_branch", drive.eligibility_branch)
    drive.eligibility_cgpa = float(body.get("eligibility_cgpa", drive.eligibility_cgpa))
    drive.eligibility_year = int(body.get("eligibility_year", drive.eligibility_year))

    if body.get("application_deadline"):
        try:
            raw_dl = body["application_deadline"]
            if isinstance(raw_dl, str) and raw_dl.endswith("Z"):
                raw_dl = raw_dl[:-1] + "+00:00"
            parsed_dl = datetime.fromisoformat(raw_dl)
            if parsed_dl.tzinfo is not None:
                parsed_dl = parsed_dl.astimezone(timezone.utc).replace(tzinfo=None)
            drive.application_deadline = parsed_dl
        except (ValueError, TypeError):
            return craft_response(
                False, message="invalid deadline format", status_code=400
            )

    db.session.commit()
    wipe_cache_pattern("drives:*")
    return craft_response(True, data=drive.to_map(), message="drive updated")


@employer_routes.route("/drives/<int:did>/close", methods=["PUT"])
@restrict_to("company")
def close_drive(did):
    uid = int(get_jwt_identity())
    prof = CompanyProfile.query.filter_by(user_id=uid).first()
    if prof is None:
        return craft_response(False, message="profile not found", status_code=404)

    drive = db.session.get(PlacementDrive, did)
    if not drive or drive.company_id != prof.id:
        return craft_response(False, message="drive not found", status_code=404)

    drive.status = "closed"
    db.session.commit()
    wipe_cache("admin:dashboard")
    wipe_cache_pattern("drives:*")
    return craft_response(True, data=drive.to_map(), message="drive closed")


# --- application management ---


@employer_routes.route("/drives/<int:did>/applications", methods=["GET"])
@restrict_to("company")
def list_applicants(did):
    uid = int(get_jwt_identity())
    prof = CompanyProfile.query.filter_by(user_id=uid).first()
    if prof is None:
        return craft_response(False, message="profile not found", status_code=404)

    drive = db.session.get(PlacementDrive, did)
    if not drive or drive.company_id != prof.id:
        return craft_response(False, message="drive not found", status_code=404)

    entries = Application.query.filter_by(drive_id=did).all()
    out = []
    for entry in entries:
        row = entry.to_map()
        if entry.student:
            row["student_branch"] = entry.student.branch
            row["student_cgpa"] = entry.student.cgpa
            row["student_year"] = entry.student.year
            row["student_email"] = (
                entry.student.user.email if entry.student.user else ""
            )
            row["student_resume_path"] = entry.student.resume_path
        out.append(row)
    return craft_response(True, data=out)


@employer_routes.route("/applications/<int:aid>/shortlist", methods=["PUT"])
@restrict_to("company")
def shortlist_applicant(aid):
    return _change_app_status(aid, "shortlisted")


@employer_routes.route("/applications/<int:aid>/select", methods=["PUT"])
@restrict_to("company")
def select_applicant(aid):
    return _change_app_status(aid, "selected")


@employer_routes.route("/applications/<int:aid>/reject", methods=["PUT"])
@restrict_to("company")
def reject_applicant(aid):
    return _change_app_status(aid, "rejected")


def _change_app_status(aid, target_status):
    uid = int(get_jwt_identity())
    prof = CompanyProfile.query.filter_by(user_id=uid).first()
    if prof is None:
        return craft_response(False, message="profile not found", status_code=404)

    entry = db.session.get(Application, aid)
    if not entry:
        return craft_response(False, message="application not found", status_code=404)

    drive = db.session.get(PlacementDrive, entry.drive_id)
    if not drive or drive.company_id != prof.id:
        return craft_response(False, message="not authorized", status_code=403)

    entry.status = target_status
    db.session.commit()
    return craft_response(
        True, data=entry.to_map(), message=f"application {target_status}"
    )


@employer_routes.route("/resume/<path:filename>", methods=["GET"])
@restrict_to("company", "admin")
def serve_resume(filename):
    dest = current_app.config["UPLOAD_FOLDER"]
    fpath = os.path.join(dest, filename)

    if not os.path.isfile(fpath):
        return craft_response(False, message="resume not found", status_code=404)

    return send_from_directory(dest, filename)
