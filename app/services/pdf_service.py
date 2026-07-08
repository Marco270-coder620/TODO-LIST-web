from datetime import datetime, timezone
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

from app.models.task import STATUS_LABELS


def generate_task_report(user, status, tasks):
    """Gera o PDF (em bytes) do relatório de tarefas de um usuário, filtrado por status.

    O timestamp de emissão é sempre o momento da geração do PDF, não a data
    de criação das tarefas.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
    )
    styles = getSampleStyleSheet()
    elements = []

    status_label = STATUS_LABELS.get(status, "Todos")
    emitted_at = datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M:%S")

    elements.append(Paragraph("Relatório de Tarefas", styles["Title"]))
    elements.append(Spacer(1, 0.5 * cm))
    elements.append(Paragraph(f"<b>Usuário:</b> {user.name}", styles["Normal"]))
    elements.append(Paragraph(f"<b>Data/hora de emissão:</b> {emitted_at}", styles["Normal"]))
    elements.append(Paragraph(f"<b>Filtro de status:</b> {status_label}", styles["Normal"]))
    elements.append(Spacer(1, 0.8 * cm))

    if not tasks:
        elements.append(Paragraph("Nenhuma tarefa encontrada para este status.", styles["Normal"]))
    else:
        table_data = [["Título", "Descrição", "Status", "Criada em"]]
        for task in tasks:
            table_data.append(
                [
                    Paragraph(task.title, styles["Normal"]),
                    Paragraph(task.description or "-", styles["Normal"]),
                    Paragraph(task.status_label, styles["Normal"]),
                    task.created_at.strftime("%d/%m/%Y %H:%M"),
                ]
            )

        table = Table(table_data, colWidths=[4 * cm, 6 * cm, 3 * cm, 3 * cm], repeatRows=1)
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#343a40")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8f9fa")]),
                ]
            )
        )
        elements.append(table)

    doc.build(elements)
    return buffer.getvalue()
