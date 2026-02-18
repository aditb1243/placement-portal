import os

from config import Config
from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_mail import Mail
from models import db
from models.user import User
from routes.admin import mgmt_routes
from routes.auth import identity_routes
from routes.company import employer_routes
from routes.student import learner_routes
from tasks import link_celery


def setup_application():
    app = Flask(__name__)
    app.config.from_object(Config)
    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    JWTManager(app)
    Mail(app)
    CORS(app)

    app.register_blueprint(identity_routes)
    app.register_blueprint(mgmt_routes)
    app.register_blueprint(employer_routes)
    app.register_blueprint(learner_routes)

    link_celery(app)

    with app.app_context():
        db.create_all()
        if not User.query.filter_by(role="admin").first():
            admin = User(email="admin@placement.edu", role="admin")
            admin.set_password("admin123")
            db.session.add(admin)
            db.session.commit()

    return app


if __name__ == "__main__":
    app = setup_application()
    app.run(debug=True, port=5000)
