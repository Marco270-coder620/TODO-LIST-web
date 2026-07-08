import os

from flask import Flask

from flask import render_template

from app.config import config_by_name
from app.extensions import db, login_manager, mail, csrf, scheduler


def create_app(config_name=None):
    config_name = config_name or os.environ.get("FLASK_ENV", "development")
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    db.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)
    csrf.init_app(app)

    from app.models.user import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    from app.auth import auth_bp

    app.register_blueprint(auth_bp)

    from app.tasks import tasks_bp

    app.register_blueprint(tasks_bp)

    from app.admin import admin_bp

    app.register_blueprint(admin_bp)

    from app.reports import reports_bp

    app.register_blueprint(reports_bp)

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("errors/404.html"), 404

    _start_scheduler(app)

    return app


def _start_scheduler(app):
    """Inicia o job de notificação de tarefas pendentes.

    Em modo debug, o reloader do Flask sobe dois processos; sem essa guarda
    o job seria registrado (e disparado) duas vezes.
    """
    if app.config["DEBUG"] and os.environ.get("WERKZEUG_RUN_MAIN") != "true":
        return

    if scheduler.running:
        return

    from app.services.scheduler_jobs import check_pending_tasks

    scheduler.add_job(
        func=check_pending_tasks,
        args=[app],
        trigger="interval",
        minutes=app.config["SCHEDULER_INTERVAL_MINUTES"],
        id="check_pending_tasks",
        replace_existing=True,
    )
    scheduler.start()
