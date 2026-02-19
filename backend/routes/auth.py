from flask import Blueprint, request
from flask_jwt_extended import create_access_token
from models import db
from models.company_profile import CompanyProfile
from models.student_profile import StudentProfile
from models.user import User
from utils.helpers import craft_response

identity_routes = Blueprint("auth", __name__, url_prefix="/api/auth")


@identity_routes.route("/register", methods=["POST"])
def register():
    payload = request.get_json()
    if not payload:
        return craft_response(False, message="missing request body", status_code=400)

    email = payload.get("email", "").strip().lower()
    pwd = payload.get("password", "")
    role = payload.get("role", "")

    if not all([email, pwd, role]):
        return craft_response(
            False, message="email, password, role required", status_code=400
        )

    if role not in ("student", "company"):
        return craft_response(
            False, message="role must be student or company", status_code=400
        )

    if len(pwd) < 4:
        return craft_response(False, message="password too short", status_code=400)

    if User.query.filter_by(email=email).first():
        return craft_response(
            False, message="email already registered", status_code=409
        )

    account = User(email=email, role=role)
    account.set_password(pwd)
    db.session.add(account)
    db.session.flush()

    if role == "company":
        org_name = payload.get("company_name", "").strip()
        if not org_name:
            db.session.rollback()
            return craft_response(
                False, message="company_name required", status_code=400
            )
        profile = CompanyProfile(
            user_id=account.id,
            company_name=org_name,
            hr_contact=payload.get("hr_contact", ""),
            website=payload.get("website", ""),
            industry=payload.get("industry", ""),
            description=payload.get("description", ""),
        )
        db.session.add(profile)

    elif role == "student":
        full_name = payload.get("name", "").strip()
        if not full_name:
            db.session.rollback()
            return craft_response(False, message="name required", status_code=400)
        profile = StudentProfile(
            user_id=account.id,
            name=full_name,
            branch=payload.get("branch", ""),
            cgpa=float(payload.get("cgpa", 0)),
            year=int(payload.get("year", 1)),
            phone=payload.get("phone", ""),
        )
        db.session.add(profile)

    db.session.commit()

    token = create_access_token(identity=str(account.id))
    return craft_response(
        True,
        data={"token": token, "user": account.to_map()},
        message="registered successfully",
        status_code=201,
    )


@identity_routes.route("/login", methods=["POST"])
def login():
    payload = request.get_json()
    if not payload:
        return craft_response(False, message="missing request body", status_code=400)

    email = payload.get("email", "").strip().lower()
    pwd = payload.get("password", "")

    if not email or not pwd:
        return craft_response(
            False, message="provide email and password", status_code=400
        )

    account = User.query.filter_by(email=email).first()
    if not account or not account.verify_password(pwd):
        return craft_response(False, message="invalid credentials", status_code=401)

    if not account.is_active:
        return craft_response(False, message="account deactivated", status_code=403)

    token = create_access_token(identity=str(account.id))
    return craft_response(
        True,
        data={"token": token, "user": account.to_map()},
        message="login successful",
    )


@identity_routes.route("/quick-login", methods=["POST"])
def quick_login():
    payload = request.get_json()
    if not payload:
        return craft_response(False, message="missing request body", status_code=400)

    email = payload.get("email", "").strip().lower()
    pwd = payload.get("password", "")
    role = payload.get("role", "")

    if not all([email, pwd, role]):
        return craft_response(
            False, message="email, password, role required", status_code=400
        )

    existing = User.query.filter_by(email=email).first()

    if existing:
        if not existing.verify_password(pwd):
            return craft_response(False, message="invalid credentials", status_code=401)
        if not existing.is_active:
            return craft_response(False, message="account deactivated", status_code=403)
        token = create_access_token(identity=str(existing.id))
        return craft_response(
            True,
            data={"token": token, "user": existing.to_map()},
            message="login successful",
        )

    # auto-register for student
    if role == "student":
        account = User(email=email, role="student")
        account.set_password(pwd)
        db.session.add(account)
        db.session.flush()

        display_name = payload.get("name", email.split("@")[0])
        profile = StudentProfile(
            user_id=account.id,
            name=display_name,
            branch=payload.get("branch", "CSE"),
            cgpa=float(payload.get("cgpa", 8.0)),
            year=int(payload.get("year", 4)),
            phone=payload.get("phone", ""),
        )
        db.session.add(profile)
        db.session.commit()

        token = create_access_token(identity=str(account.id))
        return craft_response(
            True,
            data={"token": token, "user": account.to_map()},
            message="student account created and logged in",
            status_code=201,
        )

    # auto-register for company
    if role == "company":
        account = User(email=email, role="company")
        account.set_password(pwd)
        db.session.add(account)
        db.session.flush()

        org_name = payload.get("company_name", "Demo Company")
        profile = CompanyProfile(
            user_id=account.id,
            company_name=org_name,
            hr_contact=payload.get("hr_contact", ""),
            website=payload.get("website", ""),
            industry=payload.get("industry", "Technology"),
            description=payload.get("description", ""),
        )
        db.session.add(profile)
        db.session.commit()

        token = create_access_token(identity=str(account.id))
        return craft_response(
            True,
            data={"token": token, "user": account.to_map()},
            message="company account created and logged in",
            status_code=201,
        )

    if role == "admin":
        return craft_response(False, message="invalid credentials", status_code=401)

    return craft_response(
        False, message="invalid role for quick login", status_code=400
    )
