from datetime import datetime

from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity
from models import db
from models.application import Application
from models.placement_drive import PlacementDrive
from models.student_profile import StudentProfile
from utils.cache import pull_cache, push_cache, wipe_cache
from utils.helpers import craft_response, restrict_to

learner_routes = Blueprint("student", __name__, url_prefix="/api/student")


@learner_routes.route("/dashboard", methods=["GET"])
@restrict_to("student")
def home_stats():
    uid = int(get_jwt_identity())
    stu = StudentProfile.query.filter_by(user_id=uid).first()
    if stu is None:
        return craft_response(False, message="profile not found", status_code=404)

    sid = stu.id
    applied_count = Application.query.filter_by(student_id=sid).count()
    placed = Application.query.filter_by(student_id=sid, status="selected").count()
    shortlisted_count = Application.query.filter_by(
        student_id=sid, status="shortlisted"
    ).count()
    waiting = Application.query.filter_by(student_id=sid, status="applied").count()

    return craft_response(
        True,
        data={
            "profile": stu.to_map(),
            "total_applied": applied_count,
            "selected": placed,
            "shortlisted": shortlisted_count,
            "pending": waiting,
        },
    )


# --- profile ---


@learner_routes.route("/profile", methods=["GET"])
@restrict_to("student")
def get_profile():
    uid = int(get_jwt_identity())
    stu = StudentProfile.query.filter_by(user_id=uid).first()
    if stu is None:
        return craft_response(False, message="profile not found", status_code=404)
    result = stu.to_map()
    result["email"] = stu.user.email
    return craft_response(True, data=result)


@learner_routes.route("/profile", methods=["PUT"])
@restrict_to("student")
def save_profile():
    uid = int(get_jwt_identity())
    stu = StudentProfile.query.filter_by(user_id=uid).first()
    if stu is None:
        return craft_response(False, message="profile not found", status_code=404)

    body = request.get_json()
    if not body:
        return craft_response(False, message="no data provided", status_code=400)

    stu.name = body.get("name", stu.name)
    stu.branch = body.get("branch", stu.branch)
    stu.cgpa = float(body.get("cgpa", stu.cgpa))
    stu.year = int(body.get("year", stu.year))
    stu.phone = body.get("phone", stu.phone)
    db.session.commit()

    return craft_response(True, data=stu.to_map(), message="profile updated")


@learner_routes.route("/profile/resume", methods=["POST"])
@restrict_to("student")
def attach_resume():
    uid = int(get_jwt_identity())
    stu = StudentProfile.query.filter_by(user_id=uid).first()
    if stu is None:
        return craft_response(False, message="profile not found", status_code=404)

    if "resume" not in request.files:
        return craft_response(False, message="no resume file provided", status_code=400)

    f = request.files["resume"]
    if f.filename == "":
        return craft_response(False, message="no file selected", status_code=400)

    allowed = f.filename.lower().endswith((".pdf", ".doc", ".docx"))
    if not allowed:
        return craft_response(
            False, message="only pdf/doc/docx allowed", status_code=400
        )

    import os

    from flask import current_app

    upload_dir = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_dir, exist_ok=True)

    fname = f"resume_{uid}_{f.filename}"
    f.save(os.path.join(upload_dir, fname))

    stu.resume_path = fname
    db.session.commit()

    return craft_response(True, data={"resume_path": fname}, message="resume uploaded")


# --- browse drives ---


@learner_routes.route("/drives", methods=["GET"])
@restrict_to("student")
def browse_drives():
    uid = int(get_jwt_identity())
    stu = StudentProfile.query.filter_by(user_id=uid).first()
    if stu is None:
        return craft_response(False, message="profile not found", status_code=404)

    branch_filter = request.args.get("branch", "")
    keyword = request.args.get("search", "")

    ck = f"drives:approved:{branch_filter}:{keyword}"
    hit = pull_cache(ck)
    if hit:
        return craft_response(True, data=hit)

    q = PlacementDrive.query.filter_by(status="approved")
    q = q.filter(PlacementDrive.application_deadline > datetime.utcnow())

    if branch_filter:
        q = q.filter(
            db.or_(
                PlacementDrive.eligibility_branch.ilike(f"%{branch_filter}%"),
                PlacementDrive.eligibility_branch == "",
            )
        )

    if keyword:
        pat = f"%{keyword}%"
        q = q.filter(
            db.or_(
                PlacementDrive.job_title.ilike(pat),
                PlacementDrive.job_description.ilike(pat),
            )
        )

    drives = q.order_by(PlacementDrive.application_deadline.asc()).all()

    out = []
    for drv in drives:
        row = drv.to_map()

        existing = Application.query.filter_by(
            student_id=stu.id, drive_id=drv.id
        ).first()
        row["already_applied"] = existing is not None

        eligible = True
        if drv.eligibility_cgpa > 0 and stu.cgpa < drv.eligibility_cgpa:
            eligible = False
        if (
            drv.eligibility_branch
            and stu.branch
            and stu.branch.lower() not in drv.eligibility_branch.lower()
        ):
            eligible = False
        if drv.eligibility_year and stu.year != drv.eligibility_year:
            eligible = False
        row["eligible"] = eligible

        out.append(row)

    push_cache(ck, out)
    return craft_response(True, data=out)


# --- apply ---


@learner_routes.route("/drives/<int:did>/apply", methods=["POST"])
@restrict_to("student")
def submit_application(did):
    uid = int(get_jwt_identity())
    stu = StudentProfile.query.filter_by(user_id=uid).first()
    if stu is None:
        return craft_response(False, message="profile not found", status_code=404)

    if stu.is_blacklisted:
        return craft_response(False, message="account is blacklisted", status_code=403)

    drive = db.session.get(PlacementDrive, did)
    if drive is None:
        return craft_response(False, message="drive not found", status_code=404)

    if drive.status != "approved":
        return craft_response(False, message="drive not approved", status_code=400)

    if drive.application_deadline <= datetime.utcnow():
        return craft_response(False, message="deadline has passed", status_code=400)

    already = Application.query.filter_by(student_id=stu.id, drive_id=did).first()
    if already:
        return craft_response(
            False, message="already applied to this drive", status_code=409
        )

    if drive.eligibility_cgpa > 0 and stu.cgpa < drive.eligibility_cgpa:
        return craft_response(
            False, message="cgpa below minimum requirement", status_code=400
        )
    if (
        drive.eligibility_branch
        and stu.branch
        and stu.branch.lower() not in drive.eligibility_branch.lower()
    ):
        return craft_response(False, message="branch not eligible", status_code=400)
    if drive.eligibility_year and stu.year != drive.eligibility_year:
        return craft_response(False, message="year does not match", status_code=400)

    entry = Application(student_id=stu.id, drive_id=did)
    db.session.add(entry)
    db.session.commit()

    wipe_cache("admin:dashboard")
    return craft_response(
        True,
        data=entry.to_map(),
        message="application submitted",
        status_code=201,
    )


# --- applications ---


@learner_routes.route("/applications", methods=["GET"])
@restrict_to("student")
def my_applications():
    uid = int(get_jwt_identity())
    stu = StudentProfile.query.filter_by(user_id=uid).first()
    if stu is None:
        return craft_response(False, message="profile not found", status_code=404)

    st = request.args.get("status")
    q = Application.query.filter_by(student_id=stu.id)
    if st:
        q = q.filter_by(status=st)

    rows = q.order_by(Application.application_date.desc()).all()
    return craft_response(True, data=[a.to_map() for a in rows])


# --- history (final outcomes) ---


@learner_routes.route("/history", methods=["GET"])
@restrict_to("student")
def past_results():
    uid = int(get_jwt_identity())
    stu = StudentProfile.query.filter_by(user_id=uid).first()
    if stu is None:
        return craft_response(False, message="profile not found", status_code=404)

    rows = (
        Application.query.filter_by(student_id=stu.id)
        .filter(Application.status.in_(["selected", "rejected"]))
        .order_by(Application.application_date.desc())
        .all()
    )
    return craft_response(True, data=[r.to_map() for r in rows])


# --- export csv async ---


@learner_routes.route("/export", methods=["POST"])
@restrict_to("student")
def trigger_csv_export():
    uid = int(get_jwt_identity())
    stu = StudentProfile.query.filter_by(user_id=uid).first()
    if stu is None:
        return craft_response(False, message="profile not found", status_code=404)

    try:
        from tasks.export_task import export_student_csv

        job = export_student_csv.delay(stu.id, stu.user.email)
        return craft_response(
            True,
            data={"task_id": job.id},
            message="export queued, check your email shortly",
        )
    except Exception as exc:
        return craft_response(
            False, message=f"could not start export: {exc}", status_code=500
        )
