from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user

from app.admin import admin_bp
from app.admin.forms import AdminUserCreateForm, AdminUserEditForm
from app.extensions import db
from app.models.user import User
from app.models.task import Task, STATUS_CHOICES, STATUS_LABELS
from app.utils.decorators import admin_required


@admin_bp.route("/users")
@login_required
@admin_required
def list_users():
    users = User.query.order_by(User.name).all()
    return render_template("admin/users.html", users=users)


@admin_bp.route("/users/new", methods=["GET", "POST"])
@login_required
@admin_required
def new_user():
    form = AdminUserCreateForm()
    if form.validate_on_submit():
        user = User(
            name=form.name.data,
            email=form.email.data.lower(),
            username=form.username.data,
            role=form.role.data,
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash("Usuário cadastrado com sucesso.", "success")
        return redirect(url_for("admin.list_users"))

    return render_template("admin/user_form.html", form=form, is_edit=False)


@admin_bp.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        abort(404)

    form = AdminUserEditForm(user_id=user.id, obj=user)
    if form.validate_on_submit():
        user.name = form.name.data
        user.email = form.email.data.lower()
        db.session.commit()
        flash("Usuário atualizado com sucesso.", "success")
        return redirect(url_for("admin.list_users"))

    return render_template("admin/user_form.html", form=form, is_edit=True, user=user)


@admin_bp.route("/users/<int:user_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        abort(404)

    if user.id == current_user.id:
        flash("Você não pode excluir a si mesmo.", "danger")
        return redirect(url_for("admin.list_users"))

    db.session.delete(user)
    db.session.commit()
    flash("Usuário excluído com sucesso.", "info")
    return redirect(url_for("admin.list_users"))


@admin_bp.route("/dashboard")
@login_required
@admin_required
def dashboard():
    status_filter = request.args.get("status")
    user_filter = request.args.get("user_id", type=int)

    query = Task.query
    if status_filter in STATUS_LABELS:
        query = query.filter_by(status=status_filter)
    if user_filter:
        query = query.filter_by(user_id=user_filter)

    tasks = query.order_by(Task.created_at.desc()).all()
    users = User.query.order_by(User.name).all()

    return render_template(
        "admin/dashboard.html",
        tasks=tasks,
        users=users,
        status_choices=STATUS_CHOICES,
        status_filter=status_filter,
        user_filter=user_filter,
    )
