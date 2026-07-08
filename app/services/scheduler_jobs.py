import logging
from datetime import datetime, timezone

from app.extensions import db
from app.models.user import User
from app.models.task import Task, STATUS_CONCLUIDA
from app.services.email_service import send_pending_tasks_email

logger = logging.getLogger(__name__)


def check_pending_tasks(app):
    """Job agendado: para cada usuário com tarefas pendentes (status != Concluída),
    envia um e-mail consolidado e marca as tarefas como notificadas.
    """
    with app.app_context():
        pending_tasks = (
            Task.query.filter(Task.status != STATUS_CONCLUIDA)
            .order_by(Task.user_id)
            .all()
        )

        tasks_by_user = {}
        for task in pending_tasks:
            tasks_by_user.setdefault(task.user_id, []).append(task)

        if not tasks_by_user:
            logger.info("Nenhuma tarefa pendente encontrada. Nada a notificar.")
            return

        now = datetime.now(timezone.utc)
        for user_id, tasks in tasks_by_user.items():
            user = db.session.get(User, user_id)
            if user is None:
                continue

            send_pending_tasks_email(user, tasks)
            for task in tasks:
                task.last_notified_at = now

        db.session.commit()
        logger.info("Notificação de tarefas pendentes enviada para %d usuário(s).", len(tasks_by_user))
