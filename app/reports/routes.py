from flask import request, abort, Response
from flask_login import login_required, current_user

from app.reports import reports_bp
from app.models.task import Task, STATUS_CHOICES, STATUS_LABELS
from app.services.pdf_service import generate_task_report


@reports_bp.route("/")
@login_required
def select():
    from flask import render_template

    return render_template("reports/select.html", status_choices=STATUS_CHOICES)


@reports_bp.route("/generate")
@login_required
def generate():
    status = request.args.get("status")
    if status not in STATUS_LABELS:
        abort(400)

    tasks = (
        Task.query.filter_by(user_id=current_user.id, status=status)
        .order_by(Task.created_at.desc())
        .all()
    )

    pdf_bytes = generate_task_report(current_user, status, tasks)

    return Response(
        pdf_bytes,
        mimetype="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=relatorio_tarefas_{status}.pdf"
        },
    )
