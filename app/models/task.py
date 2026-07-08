from datetime import datetime, timezone

from app.extensions import db

STATUS_A_FAZER = "a_fazer"
STATUS_EM_ANDAMENTO = "em_andamento"
STATUS_CONCLUIDA = "concluida"

STATUS_CHOICES = [
    (STATUS_A_FAZER, "A fazer"),
    (STATUS_EM_ANDAMENTO, "Em andamento"),
    (STATUS_CONCLUIDA, "Concluída"),
]

STATUS_LABELS = dict(STATUS_CHOICES)


class Task(db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), nullable=False, default=STATUS_A_FAZER)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
    last_notified_at = db.Column(db.DateTime, nullable=True)

    @property
    def status_label(self) -> str:
        return STATUS_LABELS.get(self.status, self.status)

    def __repr__(self) -> str:
        return f"<Task {self.title!r} ({self.status})>"
