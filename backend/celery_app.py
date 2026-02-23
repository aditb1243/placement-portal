import os
import sys

# critical: add backend to path before any imports
_backend = os.path.dirname(os.path.abspath(__file__))
if _backend not in sys.path:
    sys.path.insert(0, _backend)

from celery import Celery

celery_app = Celery(
    "portal_worker",
    broker="redis://localhost:6379/1",
    backend="redis://localhost:6379/2",
)

celery_app.conf.update(
    timezone="Asia/Kolkata",
    broker_connection_retry_on_startup=True,
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    beat_schedule={
        "remind-students": {
            "task": "tasks.scheduled.send_daily_reminders",
            "schedule": 86400.0,
        },
        "monthly-summary": {
            "task": "tasks.scheduled.send_monthly_report",
            "schedule": 2592000.0,
        },
    },
)


class ContextTask(celery_app.Task):
    _app = None

    def __call__(self, *args, **kwargs):
        # ensure path for subprocess
        if _backend not in sys.path:
            sys.path.insert(0, _backend)

        if ContextTask._app is None:
            from config import Config
            from flask import Flask
            from flask_mail import Mail
            from models import db

            app = Flask(__name__)
            app.config.from_object(Config)
            os.makedirs(app.instance_path, exist_ok=True)
            db.init_app(app)
            Mail(app)
            ContextTask._app = app

        with ContextTask._app.app_context():
            return self.run(*args, **kwargs)


celery_app.Task = ContextTask
