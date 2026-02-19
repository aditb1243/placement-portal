from functools import wraps

from flask import jsonify
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from models import db
from models.user import User


def craft_response(ok, data=None, message="", status_code=200):
    body = {"success": ok, "data": data, "message": message}
    return jsonify(body), status_code


def restrict_to(*allowed_roles):
    """gate access based on user role"""

    def wrapper(fn):
        @wraps(fn)
        def decorated(*args, **kwargs):
            verify_jwt_in_request()
            uid = get_jwt_identity()
            account = db.session.get(User, int(uid))
            if account is None:
                return craft_response(False, message="user not found", status_code=404)
            if not account.is_active:
                return craft_response(
                    False, message="account deactivated", status_code=403
                )
            if account.role not in allowed_roles:
                return craft_response(False, message="access denied", status_code=403)
            return fn(*args, **kwargs)

        return decorated

    return wrapper
