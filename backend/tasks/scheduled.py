from datetime import datetime, timedelta

from tasks import celery_app


@celery_app.task(name="tasks.scheduled.send_daily_reminders")
def send_daily_reminders():
    from flask import current_app
    from flask_mail import Mail, Message
    from models.application import Application
    from models.placement_drive import PlacementDrive
    from models.student_profile import StudentProfile

    now = datetime.utcnow()
    cutoff = now + timedelta(days=2)

    # drives closing within 48 hours
    approaching = PlacementDrive.query.filter(
        PlacementDrive.status == "approved",
        PlacementDrive.application_deadline > now,
        PlacementDrive.application_deadline <= cutoff,
    ).all()

    if not approaching:
        return {"outcome": "nothing_pending"}

    active_students = StudentProfile.query.filter_by(is_blacklisted=False).all()
    if not active_students:
        return {"outcome": "no_recipients"}

    mailer = Mail(current_app._get_current_object())
    dispatched = 0

    for stu in active_students:
        if not stu.user or not stu.user.is_active:
            continue

        # filter out drives student already applied to
        pending_drives = []
        for drv in approaching:
            already_in = Application.query.filter_by(
                student_id=stu.id, drive_id=drv.id
            ).first()
            if not already_in:
                pending_drives.append(drv)

        if not pending_drives:
            continue

        listing = ""
        for d in pending_drives:
            org = d.company.company_name if d.company else "N/A"
            deadline_str = d.application_deadline.strftime("%d %b %Y, %H:%M")
            listing += f"  - {d.job_title} at {org} (closes: {deadline_str})\n"

        try:
            letter = Message(
                subject="Reminder: Placement Drives Closing Soon",
                recipients=[stu.user.email],
                body=(
                    f"Dear {stu.name},\n\n"
                    f"These drives have deadlines approaching:\n\n"
                    f"{listing}\n"
                    f"Make sure to apply before they close.\n\n"
                    f"Best,\nPlacement Cell"
                ),
                sender=current_app.config["MAIL_DEFAULT_SENDER"],
            )
            mailer.send(letter)
            dispatched += 1
        except Exception as exc:
            print(f"reminder to {stu.user.email} failed: {exc}")

    return {"outcome": "completed", "sent": dispatched}


@celery_app.task(name="tasks.scheduled.send_monthly_report")
def send_monthly_report():
    from flask import current_app
    from flask_mail import Mail, Message
    from models.application import Application
    from models.company_profile import CompanyProfile
    from models.placement_drive import PlacementDrive
    from models.student_profile import StudentProfile
    from models.user import User

    now = datetime.utcnow()
    this_month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    if now.month == 1:
        prev_month_start = this_month_start.replace(year=now.year - 1, month=12)
    else:
        prev_month_start = this_month_start.replace(month=now.month - 1)

    # aggregate numbers for previous month
    drives_count = PlacementDrive.query.filter(
        PlacementDrive.created_at >= prev_month_start,
        PlacementDrive.created_at < this_month_start,
    ).count()

    apps_count = Application.query.filter(
        Application.application_date >= prev_month_start,
        Application.application_date < this_month_start,
    ).count()

    placed_count = Application.query.filter(
        Application.application_date >= prev_month_start,
        Application.application_date < this_month_start,
        Application.status == "selected",
    ).count()

    all_students = StudentProfile.query.count()
    all_companies = CompanyProfile.query.count()
    all_drives = PlacementDrive.query.count()

    period_label = prev_month_start.strftime("%B %Y")

    report_html = f"""
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, sans-serif; margin: 20px; color: #333; }}
            h1 {{ color: #1a5276; border-bottom: 2px solid #2980b9; padding-bottom: 8px; }}
            h2 {{ color: #2c3e50; margin-top: 24px; }}
            table {{ border-collapse: collapse; width: 100%; margin: 12px 0 24px 0; }}
            th {{ background: #2980b9; color: #fff; padding: 10px 14px; text-align: left; }}
            td {{ border: 1px solid #ddd; padding: 9px 14px; }}
            tr:nth-child(even) td {{ background: #f7f9fc; }}
            .info-box {{ background: #eaf2f8; padding: 14px; border-radius: 6px; margin: 14px 0; }}
            .footer {{ color: #888; font-size: 0.85em; margin-top: 30px; }}
        </style>
    </head>
    <body>
        <h1>Placement Cell - Monthly Summary</h1>
        <h2>{period_label}</h2>

        <div class="info-box">
            <h3>Activity This Month</h3>
            <table>
                <tr><th>Indicator</th><th>Value</th></tr>
                <tr><td>New Drives Posted</td><td>{drives_count}</td></tr>
                <tr><td>Applications Received</td><td>{apps_count}</td></tr>
                <tr><td>Students Placed</td><td>{placed_count}</td></tr>
            </table>
        </div>

        <div class="info-box">
            <h3>Cumulative Numbers</h3>
            <table>
                <tr><th>Category</th><th>Total</th></tr>
                <tr><td>Registered Students</td><td>{all_students}</td></tr>
                <tr><td>Partner Companies</td><td>{all_companies}</td></tr>
                <tr><td>Placement Drives</td><td>{all_drives}</td></tr>
            </table>
        </div>

        <p class="footer">Auto-generated on {now.strftime("%d %b %Y, %H:%M")} UTC</p>
    </body>
    </html>
    """

    admin_user = User.query.filter_by(role="admin").first()
    if not admin_user:
        return {"outcome": "no_admin_found"}

    try:
        mailer = Mail(current_app._get_current_object())
        letter = Message(
            subject=f"Monthly Placement Summary - {period_label}",
            recipients=[admin_user.email],
            html=report_html,
            sender=current_app.config["MAIL_DEFAULT_SENDER"],
        )
        mailer.send(letter)
    except Exception as exc:
        print(f"monthly report dispatch failed: {exc}")
        return {"outcome": "error", "detail": str(exc)}

    return {"outcome": "sent", "period": period_label}
