import logging

from flask import current_app, render_template
from flask_mail import Message

from app.extensions import mail

logger = logging.getLogger(__name__)


def send_pending_tasks_email(user, tasks):
    """Envia (ou loga, em modo console) um e-mail consolidado com as
    tarefas pendentes (status != Concluída) de um usuário.
    """
    subject = f"[TODO List] Você tem {len(tasks)} tarefa(s) pendente(s)"
    body = render_template("email/pending_tasks.txt", user=user, tasks=tasks)

    backend = current_app.config.get("MAIL_BACKEND", "console")

    if backend == "console":
        logger.info(
            "=== [MAIL_BACKEND=console] E-mail para %s <%s> ===\nAssunto: %s\n%s",
            user.name,
            user.email,
            subject,
            body,
        )
        return

    msg = Message(subject=subject, recipients=[user.email], body=body)
    mail.send(msg)
