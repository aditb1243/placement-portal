import os
import sys

# ensure backend is in path
_backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

from celery_app import celery_app

# register task modules
from tasks import export_task, scheduled  # noqa: F401, E402


def link_celery(app):
    celery_app.conf.broker_url = app.config["CELERY_BROKER_URL"]
    celery_app.conf.result_backend = app.config["CELERY_RESULT_BACKEND"]

    class BoundTask(celery_app.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery_app.Task = BoundTask
    return celery_app


__all__ = ["celery_app", "link_celery"]
