from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length

from app.models.task import STATUS_CHOICES


class TaskForm(FlaskForm):
    title = StringField("Título", validators=[DataRequired(), Length(max=150)])
    description = TextAreaField("Descrição")
    status = SelectField("Status", choices=STATUS_CHOICES, validators=[DataRequired()])
    submit = SubmitField("Salvar")
