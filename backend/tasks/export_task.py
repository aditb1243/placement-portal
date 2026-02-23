import csv
import io

from tasks import celery_app


@celery_app.task(name="tasks.export_task.export_student_csv")
def export_student_csv(sid, recipient):
    from flask import current_app
    from flask_mail import Mail, Message
    from models.application import Application

    rows = (
        Application.query.filter_by(student_id=sid)
        .order_by(Application.application_date.desc())
        .all()
    )

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "Sl No",
            "Organisation",
            "Role",
            "Current Status",
            "Date Applied",
        ]
    )

    for idx, entry in enumerate(rows, start=1):
        org = ""
        role = ""
        if entry.drive:
            role = entry.drive.job_title
            if entry.drive.company:
                org = entry.drive.company.company_name

        writer.writerow(
            [
                idx,
                org,
                role,
                entry.status,
                entry.application_date.strftime("%d-%m-%Y %H:%M"),
            ]
        )

    csv_content = buf.getvalue()
    buf.close()

    try:
        mailer = Mail(current_app._get_current_object())
        letter = Message(
            subject="Placement Applications - Export",
            recipients=[recipient],
            body="Hi,\n\nPlease find your application records attached.\n\nRegards,\nPlacement Cell",
            sender=current_app.config["MAIL_DEFAULT_SENDER"],
        )
        letter.attach("placement_applications.csv", "text/csv", csv_content)
        mailer.send(letter)
    except Exception as exc:
        print(f"csv mail dispatch failed: {exc}")

    return {"done": True, "count": len(rows)}
