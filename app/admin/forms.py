from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError

from app.models.user import User

ROLE_CHOICES = [("user", "Usuário comum"), ("admin", "Administrador")]


class AdminUserCreateForm(FlaskForm):
    name = StringField("Nome completo", validators=[DataRequired(), Length(max=120)])
    email = StringField("E-mail", validators=[DataRequired(), Email(), Length(max=120)])
    username = StringField("Usuário", validators=[DataRequired(), Length(min=3, max=80)])
    password = PasswordField("Senha", validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField(
        "Confirmar senha",
        validators=[DataRequired(), EqualTo("password", message="As senhas não coincidem.")],
    )
    role = SelectField("Perfil", choices=ROLE_CHOICES, validators=[DataRequired()])
    submit = SubmitField("Cadastrar")

    def validate_email(self, field):
        if User.query.filter_by(email=field.data.lower()).first():
            raise ValidationError("Já existe um usuário cadastrado com este e-mail.")

    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError("Já existe um usuário com este nome de usuário.")


class AdminUserEditForm(FlaskForm):
    """Edição restrita a nome e e-mail, conforme requisito do painel admin."""

    name = StringField("Nome completo", validators=[DataRequired(), Length(max=120)])
    email = StringField("E-mail", validators=[DataRequired(), Email(), Length(max=120)])
    submit = SubmitField("Salvar")

    def __init__(self, user_id, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._user_id = user_id

    def validate_email(self, field):
        existing = User.query.filter_by(email=field.data.lower()).first()
        if existing and existing.id != self._user_id:
            raise ValidationError("Já existe um usuário cadastrado com este e-mail.")
