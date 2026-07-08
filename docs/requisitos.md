# Requisitos e Histórias de Usuário — Sistema TODO-LIST

Este documento descreve os requisitos funcionais, não funcionais e as
histórias de usuário do sistema, com base na implementação real do projeto
(models em `app/models/`, blueprints `auth`, `tasks`, `admin`, `reports`, e
serviços em `app/services/`).

## Requisitos Funcionais (RF)

| Código | Descrição | Prioridade |
|---|---|---|
| RF01 | O sistema deve permitir que um visitante se cadastre informando nome, e-mail, username e senha (`auth.register`), com validação de e-mail válido e unicidade de e-mail/username. | Alta |
| RF02 | O sistema deve permitir login via username e senha, com sessão gerenciada por Flask-Login (`auth.login`). | Alta |
| RF03 | O sistema deve permitir logout, encerrando a sessão do usuário (`auth.logout`). | Alta |
| RF04 | O sistema deve permitir que o usuário logado crie uma nova tarefa com título (obrigatório), descrição (opcional) e status inicial (`tasks.new_task`). | Alta |
| RF05 | O sistema deve listar apenas as tarefas do próprio usuário logado, com filtro opcional por status (`tasks.list_tasks`). | Alta |
| RF06 | O sistema deve permitir que o usuário edite título, descrição e status de uma tarefa própria (`tasks.edit_task`). | Alta |
| RF07 | O sistema deve permitir a atualização rápida do status de uma tarefa própria sem abrir o formulário completo, via botão "Concluir" (`tasks.update_status`). | Média |
| RF08 | O sistema deve permitir que o usuário exclua uma tarefa própria (`tasks.delete_task`). | Alta |
| RF09 | O sistema deve impedir que um usuário visualize, edite, exclua ou altere o status de uma tarefa que não seja sua, retornando 404 (não 403) para não confirmar a existência do ID a um atacante. | Alta |
| RF10 | O sistema deve permitir que um administrador liste todos os usuários cadastrados (`admin.list_users`). | Alta |
| RF11 | O sistema deve permitir que um administrador cadastre um novo usuário, incluindo a definição do perfil (usuário comum ou administrador) (`admin.new_user`). | Média |
| RF12 | O sistema deve permitir que um administrador edite o nome e o e-mail de um usuário existente (`admin.edit_user`) — username e perfil não são editáveis por esta tela. | Média |
| RF13 | O sistema deve permitir que um administrador exclua outro usuário do sistema, o que também exclui em cascata todas as tarefas desse usuário (`admin.delete_user`). | Média |
| RF14 | O sistema deve impedir que um administrador exclua a própria conta enquanto estiver logado com ela. | Média |
| RF15 | O sistema deve restringir todas as rotas administrativas a usuários com perfil `admin`, retornando 403 para usuários comuns (`@admin_required`). | Alta |
| RF16 | O sistema deve exibir um dashboard administrativo com as tarefas de todos os usuários do sistema, com filtro por usuário e por status (`admin.dashboard`). | Média |
| RF17 | O sistema deve enviar automaticamente, em intervalos configuráveis, um e-mail para cada usuário com tarefas pendentes (status diferente de "Concluída"), consolidando todas as tarefas pendentes em uma única mensagem (`check_pending_tasks` + `send_pending_tasks_email`). | Média |
| RF18 | O sistema deve registrar a data/hora da última notificação de cada tarefa (`last_notified_at`) ao enviar o e-mail de pendências. | Média |
| RF19 | O sistema deve permitir que o usuário logado escolha o status desejado (A fazer / Em andamento / Concluída) em uma tela de seleção antes de gerar o relatório (`reports.select`, rota `GET /reports/`). | Média |
| RF20 | O sistema deve permitir que o usuário logado gere um relatório em PDF de suas próprias tarefas, filtrado pelo status escolhido na tela de seleção (`reports.generate`). | Média |
| RF21 | O relatório em PDF deve conter nome do usuário, data/hora de emissão do relatório, e a lista de tarefas filtradas com título, descrição, status e data de criação. | Média |
| RF22 | O relatório em PDF deve ser gerado normalmente (sem erro), exibindo a mensagem "Nenhuma tarefa encontrada para este status", quando o usuário não possuir tarefas no status escolhido. | Média |

## Requisitos Não Funcionais (RNF)

| Código | Descrição |
|---|---|
| RNF01 | O sistema deve persistir os dados em um banco relacional (SQLite em desenvolvimento), usando SQLAlchemy como ORM, com modelagem 1:N entre `User` e `Task`. |
| RNF02 | As senhas dos usuários devem ser armazenadas exclusivamente como hash (`werkzeug.security.generate_password_hash`), nunca em texto puro. |
| RNF03 | Todos os formulários e requisições de escrita (POST) devem ser protegidos contra CSRF (`Flask-WTF CSRFProtect`, habilitado globalmente na application factory). |
| RNF04 | O isolamento de dados entre usuários deve ser garantido a nível de consulta ao banco (filtro `user_id=current_user.id` na query), nunca buscando todos os registros e filtrando em Python. |
| RNF05 | A interface deve ser responsiva, construída com Bootstrap 5 e Jinja2, com layout único (`base.html`) reaproveitado por todas as páginas. |
| RNF06 | O código deve ser organizado em camadas e blueprints separados por responsabilidade: `models` (dados), `auth`/`tasks`/`admin`/`reports` (rotas HTTP), `services` (e-mail, scheduler, PDF), `templates` (apresentação). |
| RNF07 | As configurações sensíveis e variáveis de ambiente (chave secreta, string de conexão do banco, credenciais SMTP, intervalo do scheduler) devem ser lidas de um arquivo `.env`, nunca hardcoded no código-fonte (`app/config.py` + `python-dotenv`). |
| RNF08 | O job agendado de notificação por e-mail não deve ser executado em duplicidade quando o servidor roda em modo debug com reloader ativo (checagem de `WERKZEUG_RUN_MAIN` antes de iniciar o `BackgroundScheduler`). |
| RNF09 | A geração de relatórios em PDF não deve travar ou lançar erro quando não houver tarefas para o filtro selecionado; deve sempre retornar um PDF válido. |
| RNF10 | A validação de dados de entrada (e-mail, campos obrigatórios, tamanho, confirmação de senha, unicidade de e-mail/username) deve ocorrer no backend via WTForms, independentemente de validações client-side. |

## Histórias de Usuário (HU)

| ID | História | Critérios de Aceite |
|---|---|---|
| HU01 | Como visitante, quero me cadastrar no sistema informando nome, e-mail, username e senha, para poder gerenciar minhas próprias tarefas. | Deve rejeitar cadastro com e-mail já existente ou username já existente (mensagem de erro do formulário); deve rejeitar senha e confirmação diferentes; deve criar o usuário com `role="user"` e senha armazenada como hash. |
| HU02 | Como usuário cadastrado, quero fazer login com meu username e senha, para acessar minhas tarefas. | Login com credenciais corretas deve retornar 302 e redirecionar para a listagem de tarefas (ou dashboard, se admin); login com senha incorreta deve exibir mensagem de erro e não autenticar. |
| HU03 | Como usuário logado, quero fazer logout, para encerrar minha sessão com segurança. | Após logout, tentar acessar uma rota protegida (ex.: `/tasks/`) deve redirecionar para a tela de login. |
| HU04 | Como usuário comum, quero criar uma nova tarefa com título, descrição e status, para organizar o que preciso fazer. | POST em `/tasks/new` com título preenchido deve persistir a tarefa no banco com o `user_id` do usuário logado e redirecionar (302) para a listagem. |
| HU05 | Como usuário comum, quero ver apenas as minhas tarefas na listagem, para não me confundir com tarefas de outras pessoas. | A query de listagem deve filtrar por `user_id=current_user.id`; tarefas de outros usuários não devem aparecer na tabela, mesmo existindo no banco. |
| HU06 | Como usuário comum, quero editar título, descrição e status de uma tarefa minha, para manter as informações atualizadas. | POST em `/tasks/<id>/edit` de uma tarefa própria deve persistir as alterações e redirecionar (302); os dados devem ser confirmáveis por consulta direta ao banco após a edição. |
| HU07 | Como usuário comum, quero marcar rapidamente uma tarefa como concluída sem abrir o formulário inteiro, para agilizar meu fluxo de trabalho. | POST em `/tasks/<id>/status` com `status=concluida` de uma tarefa própria deve atualizar apenas o campo status e redirecionar (302). |
| HU08 | Como usuário comum, quero excluir uma tarefa minha, para remover itens que não preciso mais acompanhar. | POST em `/tasks/<id>/delete` de uma tarefa própria deve remover o registro do banco e redirecionar (302). |
| HU09 | Como usuário comum, quero que o sistema me impeça de acessar ou alterar tarefas de outros usuários mesmo manipulando a URL, para garantir a privacidade dos dados de todos. | `GET /tasks/<id>/edit`, `POST /tasks/<id>/delete` e `POST /tasks/<id>/status` para uma tarefa de outro usuário devem retornar 404; a tarefa alvo não deve sofrer nenhuma alteração no banco após a tentativa (testado com o usuário "joaoteste" tentando alterar tarefa da "maria"). |
| HU10 | Como administrador, quero listar todos os usuários cadastrados no sistema, para ter visão geral da base de usuários. | `GET /admin/users` deve retornar 200 para um usuário com `role=admin` e exibir nome, e-mail, username e perfil de cada usuário. |
| HU11 | Como administrador, quero cadastrar um novo usuário definindo seu perfil, para criar contas administrativas ou de usuários comuns conforme necessário. | POST em `/admin/users/new` com dados válidos deve criar o usuário com o `role` escolhido e redirecionar (302); e-mail/username duplicados devem ser rejeitados pelo formulário. |
| HU12 | Como administrador, quero editar o nome e e-mail de um usuário existente, para corrigir cadastros sem precisar recriar a conta. | POST em `/admin/users/<id>/edit` deve atualizar apenas nome e e-mail no banco; o formulário de edição não deve expor campos de username, senha ou perfil. |
| HU13 | Como administrador, quero excluir um usuário do sistema, para remover contas inválidas ou indesejadas. | POST em `/admin/users/<id>/delete` deve remover o usuário e, em cascata, todas as suas tarefas do banco; a exclusão da própria conta logada deve ser bloqueada com mensagem de erro, sem remover o registro. |
| HU14 | Como administrador, quero que rotas administrativas sejam inacessíveis a usuários comuns, para proteger a gestão do sistema. | `GET /admin/users` e `GET /admin/dashboard` acessados por um usuário com `role=user` devem retornar 403. |
| HU15 | Como administrador, quero visualizar um dashboard com as tarefas de todos os usuários, filtrando por usuário e por status, para acompanhar o andamento geral do sistema. | `GET /admin/dashboard` deve listar tarefas de múltiplos usuários (não apenas do admin logado) e respeitar os filtros `user_id` e `status` passados via querystring. |
| HU16 | Como usuário comum, quero receber um e-mail periódico com minhas tarefas pendentes, para não esquecer do que ainda precisa ser feito. | O job `check_pending_tasks` deve selecionar apenas tarefas com status diferente de "Concluída", agrupar por usuário e disparar um e-mail por usuário com a lista consolidada; após o envio, `last_notified_at` de cada tarefa notificada deve ser atualizado. |
| HU17 | Como usuário comum, quero gerar um relatório em PDF das minhas tarefas filtradas por status, para ter um documento formal do meu progresso. | `GET /reports/generate?status=<status>` deve retornar um PDF (`Content-Type: application/pdf`) contendo apenas tarefas do status escolhido e pertencentes ao usuário logado; tarefas de outros usuários (ex.: admin) não devem aparecer no relatório da "maria". |
| HU18 | Como usuário comum, quero que o relatório seja gerado mesmo quando não tenho tarefas naquele status, para não me deparar com um erro do sistema. | `GET /reports/generate?status=<status>` sem tarefas correspondentes deve retornar 200 com um PDF válido contendo a mensagem "Nenhuma tarefa encontrada para este status". |
| HU19 | Como usuário logado (comum ou admin), quero ver meu nome e a data/hora exata em que o relatório foi gerado, para ter certeza da atualidade do documento. | O PDF deve conter o nome do usuário logado e um timestamp de emissão correspondente ao momento da geração (não à data de criação das tarefas). |

**Resumo:** 22 Requisitos Funcionais (RF01–RF22), 10 Requisitos Não Funcionais (RNF01–RNF10), 19 Histórias de Usuário (HU01–HU19).
