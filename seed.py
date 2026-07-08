"""Cria as tabelas do banco e popula com um admin padrão e dados de exemplo.

Uso: python seed.py
"""
from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.task import Task, STATUS_A_FAZER, STATUS_EM_ANDAMENTO, STATUS_CONCLUIDA

app = create_app()


def run():
    with app.app_context():
        db.create_all()

        if User.query.filter_by(username="admin").first() is None:
            admin = User(
                name="Administrador",
                email="admin@todolist.local",
                username="admin",
                role="admin",
            )
            admin.set_password("admin123")
            db.session.add(admin)
            print("Usuário admin criado (username=admin, senha=admin123)")
        else:
            print("Usuário admin já existe, pulando criação")

        if User.query.filter_by(username="maria").first() is None:
            maria = User(
                name="Maria Souza",
                email="maria@example.com",
                username="maria",
                role="user",
            )
            maria.set_password("maria123")
            db.session.add(maria)
            db.session.flush()

            db.session.add_all(
                [
                    Task(
                        title="Estudar SQLAlchemy",
                        description="Revisar relacionamentos 1:N e cascatas.",
                        status=STATUS_A_FAZER,
                        user_id=maria.id,
                    ),
                    Task(
                        title="Montar slides da apresentação",
                        description="Slides do trabalho de TODO-LIST.",
                        status=STATUS_EM_ANDAMENTO,
                        user_id=maria.id,
                    ),
                    Task(
                        title="Configurar ambiente virtual",
                        description="Criar venv e instalar dependências do projeto.",
                        status=STATUS_CONCLUIDA,
                        user_id=maria.id,
                    ),
                ]
            )
            print("Usuário 'maria' e tarefas de exemplo criados")
        else:
            print("Usuário 'maria' já existe, pulando criação de exemplo")

        db.session.commit()
        print("Seed concluído.")


if __name__ == "__main__":
    run()
