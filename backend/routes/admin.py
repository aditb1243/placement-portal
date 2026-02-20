from flask import Blueprint, request
from models import db
from models.application import Application
from models.company_profile import CompanyProfile
from models.placement_drive import PlacementDrive
from models.student_profile import StudentProfile
from models.user import User
from utils.cache import pull_cache, push_cache, wipe_cache, wipe_cache_pattern
from utils.helpers import craft_response, restrict_to

mgmt_routes = Blueprint("admin", __name__, url_prefix="/api/admin")


@mgmt_routes.route("/dashboard", methods=["GET"])
@restrict_to("admin")
def overview():
    cached = pull_cache("admin:dashboard")
    if cached:
        return craft_response(True, data=cached)

    numbers = {
        "total_students": StudentProfile.query.count(),
        "total_companies": CompanyProfile.query.count(),
        "total_drives": PlacementDrive.query.count(),
        "total_applications": Application.query.count(),
        "pending_companies": CompanyProfile.query.filter_by(
            approval_status="pending"
        ).count(),
        "pending_drives": PlacementDrive.query.filter_by(status="pending").count(),
        "selected_students": Application.query.filter_by(status="selected").count(),
    }
    push_cache("admin:dashboard", numbers)
    return craft_response(True, data=numbers)


# --- company management ---


@mgmt_routes.route("/companies", methods=["GET"])
@restrict_to("admin")
def list_companies():
    filter_status = request.args.get("status")
    q = CompanyProfile.query
    if filter_status:
        q = q.filter_by(approval_status=filter_status)
    records = q.all()
    return craft_response(True, data=[c.to_map() for c in records])


@mgmt_routes.route("/companies/<int:cid>/approve", methods=["PUT"])
@restrict_to("admin")
def approve_company(cid):
    record = db.session.get(CompanyProfile, cid)
    if not record:
        return craft_response(False, message="company not found", status_code=404)
    record.approval_status = "approved"
    db.session.commit()
    wipe_cache("admin:dashboard")
    return craft_response(True, data=record.to_map(), message="company approved")


@mgmt_routes.route("/companies/<int:cid>/reject", methods=["PUT"])
@restrict_to("admin")
def reject_company(cid):
    record = db.session.get(CompanyProfile, cid)
    if not record:
        return craft_response(False, message="company not found", status_code=404)
    record.approval_status = "rejected"
    db.session.commit()
    wipe_cache("admin:dashboard")
    return craft_response(True, data=record.to_map(), message="company rejected")


@mgmt_routes.route("/companies/<int:cid>/blacklist", methods=["PUT"])
@restrict_to("admin")
def toggle_blacklist(cid):
    record = db.session.get(CompanyProfile, cid)
    if not record:
        return craft_response(False, message="company not found", status_code=404)
    record.is_blacklisted = not record.is_blacklisted
    linked_user = db.session.get(User, record.user_id)
    if linked_user:
        linked_user.is_active = not record.is_blacklisted
    db.session.commit()
    wipe_cache("admin:dashboard")
    msg = "company blacklisted" if record.is_blacklisted else "company unblacklisted"
    return craft_response(True, data=record.to_map(), message=msg)


# --- student management ---


@mgmt_routes.route("/students", methods=["GET"])
@restrict_to("admin")
def list_students():
    all_students = StudentProfile.query.all()
    out = []
    for s in all_students:
        row = s.to_map()
        row["email"] = s.user.email if s.user else ""
        row["is_active"] = s.user.is_active if s.user else False
        out.append(row)
    return craft_response(True, data=out)


@mgmt_routes.route("/students/<int:sid>/deactivate", methods=["PUT"])
@restrict_to("admin")
def toggle_student_active(sid):
    student = db.session.get(StudentProfile, sid)
    if not student:
        return craft_response(False, message="student not found", status_code=404)
    linked_user = db.session.get(User, student.user_id)
    if not linked_user:
        return craft_response(False, message="user not found", status_code=404)
    linked_user.is_active = not linked_user.is_active
    student.is_blacklisted = not linked_user.is_active
    db.session.commit()
    wipe_cache("admin:dashboard")
    return craft_response(
        True,
        message="student deactivated"
        if not linked_user.is_active
        else "student activated",
    )


# --- drive management ---


@mgmt_routes.route("/drives", methods=["GET"])
@restrict_to("admin")
def list_drives():
    filter_status = request.args.get("status")
    q = PlacementDrive.query
    if filter_status:
        q = q.filter_by(status=filter_status)
    records = q.all()
    return craft_response(True, data=[d.to_map() for d in records])


@mgmt_routes.route("/drives/<int:did>/approve", methods=["PUT"])
@restrict_to("admin")
def approve_drive(did):
    record = db.session.get(PlacementDrive, did)
    if not record:
        return craft_response(False, message="drive not found", status_code=404)
    record.status = "approved"
    db.session.commit()
    wipe_cache("admin:dashboard")
    wipe_cache_pattern("drives:*")
    return craft_response(True, data=record.to_map(), message="drive approved")


@mgmt_routes.route("/drives/<int:did>/reject", methods=["PUT"])
@restrict_to("admin")
def reject_drive(did):
    record = db.session.get(PlacementDrive, did)
    if not record:
        return craft_response(False, message="drive not found", status_code=404)
    record.status = "rejected"
    db.session.commit()
    wipe_cache("admin:dashboard")
    wipe_cache_pattern("drives:*")
    return craft_response(True, data=record.to_map(), message="drive rejected")


# --- applications ---


@mgmt_routes.route("/applications", methods=["GET"])
@restrict_to("admin")
def list_applications():
    records = Application.query.all()
    return craft_response(True, data=[a.to_map() for a in records])


# --- search ---


@mgmt_routes.route("/search", methods=["GET"])
@restrict_to("admin")
def global_search():
    term = request.args.get("q", "").strip()
    if len(term) == 0:
        return craft_response(False, message="provide a search term", status_code=400)

    like_pat = f"%{term}%"

    matched_students = StudentProfile.query.filter(
        db.or_(
            StudentProfile.name.ilike(like_pat),
            StudentProfile.branch.ilike(like_pat),
        )
    ).all()

    matched_companies = CompanyProfile.query.filter(
        db.or_(
            CompanyProfile.company_name.ilike(like_pat),
            CompanyProfile.industry.ilike(like_pat),
        )
    ).all()

    matched_drives = PlacementDrive.query.filter(
        db.or_(
            PlacementDrive.job_title.ilike(like_pat),
            PlacementDrive.job_description.ilike(like_pat),
        )
    ).all()

    return craft_response(
        True,
        data={
            "students": [s.to_map() for s in matched_students],
            "companies": [c.to_map() for c in matched_companies],
            "drives": [d.to_map() for d in matched_drives],
        },
    )


# --- manual triggers for demo ---


@mgmt_routes.route("/trigger/reminders", methods=["POST"])
@restrict_to("admin")
def fire_reminders():
    try:
        from tasks.scheduled import send_daily_reminders

        job = send_daily_reminders.delay()
        return craft_response(
            True,
            data={"task_id": job.id},
            message="daily reminder job queued",
        )
    except Exception as exc:
        return craft_response(
            False, message=f"could not queue reminders: {exc}", status_code=500
        )


@mgmt_routes.route("/trigger/report", methods=["POST"])
@restrict_to("admin")
def fire_monthly_report():
    try:
        from tasks.scheduled import send_monthly_report

        job = send_monthly_report.delay()
        return craft_response(
            True,
            data={"task_id": job.id},
            message="monthly report job queued",
        )
    except Exception as exc:
        return craft_response(
            False, message=f"could not queue report: {exc}", status_code=500
        )
