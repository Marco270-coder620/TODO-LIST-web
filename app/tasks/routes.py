from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user

from app.tasks import tasks_bp
from app.tasks.forms import TaskForm
from app.extensions import db
from app.models.task import Task, STATUS_CHOICES, STATUS_LABELS


def _get_owned_task_or_404(task_id):
    """Busca uma tarefa filtrando por dono diretamente na query.

    Retorna 404 (nao 403) quando a tarefa nao existe OU nao pertence ao
    usuario logado, para nao revelar a um atacante que o ID existe.
    """
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first()
    if task is None:
        abort(404)
    return task


@tasks_bp.route("/")
@login_required
def list_tasks():
    status_filter = request.args.get("status")
    query = Task.query.filter_by(user_id=current_user.id)
    if status_filter in STATUS_LABELS:
        query = query.filter_by(status=status_filter)
    tasks = query.order_by(Task.created_at.desc()).all()
    return render_template(
        "tasks/list.html",
        tasks=tasks,
        status_choices=STATUS_CHOICES,
        status_filter=status_filter,
    )


@tasks_bp.route("/new", methods=["GET", "POST"])
@login_required
def new_task():
    form = TaskForm()
    if form.validate_on_submit():
        task = Task(
            title=form.title.data,
            description=form.description.data,
            status=form.status.data,
            user_id=current_user.id,
        )
        db.session.add(task)
        db.session.commit()
        flash("Tarefa criada com sucesso.", "success")
        return redirect(url_for("tasks.list_tasks"))

    return render_template("tasks/form.html", form=form, is_edit=False)


@tasks_bp.route("/<int:task_id>/edit", methods=["GET", "POST"])
@login_required
def edit_task(task_id):
    task = _get_owned_task_or_404(task_id)

    form = TaskForm(obj=task)
    if form.validate_on_submit():
        task.title = form.title.data
        task.description = form.description.data
        task.status = form.status.data
        db.session.commit()
        flash("Tarefa atualizada com sucesso.", "success")
        return redirect(url_for("tasks.list_tasks"))

    return render_template("tasks/form.html", form=form, is_edit=True, task=task)


@tasks_bp.route("/<int:task_id>/delete", methods=["POST"])
@login_required
def delete_task(task_id):
    task = _get_owned_task_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    flash("Tarefa excluída com sucesso.", "info")
    return redirect(url_for("tasks.list_tasks"))


@tasks_bp.route("/<int:task_id>/status", methods=["POST"])
@login_required
def update_status(task_id):
    task = _get_owned_task_or_404(task_id)

    new_status = request.form.get("status")
    if new_status not in STATUS_LABELS:
        abort(400)

    task.status = new_status
    db.session.commit()
    flash("Status atualizado com sucesso.", "success")
    return redirect(url_for("tasks.list_tasks"))
