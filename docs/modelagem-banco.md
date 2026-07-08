# Modelagem do Banco de Dados — Sistema TODO-LIST

Modelagem extraída diretamente dos models em `app/models/user.py` e
`app/models/task.py`. Banco relacional (SQLite em desenvolvimento) via
SQLAlchemy.

## Diagrama ER

```mermaid
erDiagram
    USERS ||--o{ TASKS : "possui"

    USERS {
        integer id PK
        string name
        string email UK
        string username UK
        string password_hash
        string role
        datetime created_at
    }

    TASKS {
        integer id PK
        string title
        text description
        string status
        integer user_id FK
        datetime created_at
        datetime updated_at
        datetime last_notified_at
    }
```

A cardinalidade é **1:N**: um `User` possui várias `Task`, e cada `Task`
pertence a exatamente um `User` (`Task.user_id` é obrigatório e referencia
`users.id`).

## Tabela `users`

| Coluna | Tipo | Restrições | Descrição |
|---|---|---|---|
| id | Integer | PK, auto-incremento | Identificador único do usuário. |
| name | String(120) | NOT NULL | Nome completo, usado nas telas e no relatório PDF. |
| email | String(120) | NOT NULL, UNIQUE, indexado | E-mail do usuário; validado no backend (formato + unicidade) via WTForms. |
| username | String(80) | NOT NULL, UNIQUE, indexado | Nome de usuário usado no login. |
| password_hash | String(255) | NOT NULL | Hash da senha, gerado com `werkzeug.security.generate_password_hash`. A senha em texto puro nunca é persistida. |
| role | String(20) | NOT NULL, default `"user"` | Perfil de acesso: `"user"` (comum) ou `"admin"`. Usado pela property `is_admin` e pelo decorator `@admin_required`. |
| created_at | DateTime | default `now(UTC)` | Data/hora de criação do cadastro. |

## Tabela `tasks`

| Coluna | Tipo | Restrições | Descrição |
|---|---|---|---|
| id | Integer | PK, auto-incremento | Identificador único da tarefa. |
| title | String(150) | NOT NULL | Título da tarefa, obrigatório na criação/edição. |
| description | Text | Opcional (nullable) | Descrição livre da tarefa. |
| status | String(20) | NOT NULL, default `"a_fazer"` | Um de três valores: `a_fazer`, `em_andamento`, `concluida` (constantes em `app/models/task.py`, com rótulos em português para exibição). |
| user_id | Integer | NOT NULL, FK → `users.id` | Dono da tarefa; toda consulta de listagem/edição/exclusão filtra por este campo para isolar dados entre usuários. |
| created_at | DateTime | default `now(UTC)` | Data/hora de criação da tarefa; exibida na listagem e no relatório PDF. |
| updated_at | DateTime | default/onupdate `now(UTC)` | Atualizada automaticamente a cada alteração da tarefa. |
| last_notified_at | DateTime | Opcional (nullable) | Preenchida pelo job agendado (`check_pending_tasks`) com o momento do último e-mail de pendência enviado sobre esta tarefa; `NULL` enquanto nunca foi notificada. |

## Decisões de modelagem

- **`status` como string, não como um tipo `Enum` do banco**: os três valores
  possíveis (`a_fazer`, `em_andamento`, `concluida`) são definidos como
  constantes Python em `app/models/task.py` (`STATUS_CHOICES`,
  `STATUS_LABELS`), e não como um `Enum` nativo do SQLite/SQLAlchemy. Isso
  simplifica migrações futuras (adicionar um novo status não exige alterar
  o schema do banco) e mantém a validação de valores permitidos na camada de
  aplicação (WTForms `SelectField`), que é onde ela é de fato aplicada.

- **`last_notified_at` existe para permitir controle de notificações por
  e-mail**: o job agendado (`APScheduler`) usa esse campo para registrar
  quando cada tarefa pendente foi notificada pela última vez, o que evita
  reenvios inconsistentes e permite, no futuro, implementar regras como
  "só notificar de novo após X horas" sem precisar de uma tabela separada de
  notificações.

- **Cascade delete de tarefas ao excluir um usuário**: o relacionamento em
  `User.tasks` é declarado com `cascade="all, delete-orphan"`. Isso significa
  que excluir um usuário (via painel admin) remove automaticamente todas as
  suas tarefas do banco, evitando registros órfãos em `tasks` com um
  `user_id` que não existe mais em `users`.

- **`email` e `username` são únicos e indexados**: além da validação de
  unicidade feita no formulário (`validate_email`/`validate_username` em
  `app/auth/forms.py` e `app/admin/forms.py`), a constraint `UNIQUE` no banco
  garante essa regra mesmo em cenários de concorrência, e o índice acelera
  as buscas usadas no login e nas validações.

- **Datas armazenadas em UTC**: `created_at`, `updated_at` e
  `last_notified_at` usam `datetime.now(timezone.utc)` como default, evitando
  ambiguidade de fuso horário ao comparar/ordenar tarefas ou ao calcular
  quando reenviar notificações.
