# ExoApi — API de Gerenciamento de Projetos (FastAPI)

API desenvolvida como **atividade de entrega do SENAI** (unidade curricular Desenvolvimento de Sistemas) para o gerenciamento de projetos do aplicativo **ExoApi**. Ela permite consultar, cadastrar, atualizar e excluir projetos, com persistência em banco de dados, autenticação JWT protegendo as operações de escrita e documentação automática no Swagger.

## Por que FastAPI?

- É um framework moderno e rápido para construir APIs com Python.
- Gera **documentação automática e interativa** (Swagger) em `/docs`, sem nenhum esforço extra: dá para testar todos os endpoints pelo navegador.
- Valida os dados de entrada automaticamente com o Pydantic, devolvendo erro `422` com a explicação quando algo está errado.

## Requisitos

- **Python 3.10** ou superior
- **VS Code** (recomendado), com as extensões indicadas em `.vscode/extensions.json`:
  - Python (Microsoft)
  - Pylance
  - REST Client (para executar o arquivo `requests.http`)

## Criando o ambiente virtual (venv)

O ambiente virtual isola as dependências deste projeto das demais instalações do computador. Crie e ative **antes** de instalar os pacotes:

### Windows (PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## Instalando as dependências

Com o ambiente virtual ativo:

```bash
pip install -r requirements.txt
```

Dependências do projeto: `fastapi`, `uvicorn[standard]`, `sqlalchemy`, `pyjwt` e `python-multipart` (necessário para o formulário de login OAuth2).

## Executando a API

```bash
python -m uvicorn app.main:app --reload
```

A API sobe em **http://localhost:8000**. Na primeira execução, o arquivo de banco de dados `exoapi.db` é criado automaticamente, já com o usuário de teste e os dois projetos de exemplo (veja a seção "Dados iniciais").

- Página inicial: http://localhost:8000/
- **Documentação (Swagger): http://localhost:8000/docs**

## Endpoints

| Método | Rota | Descrição | Status de sucesso | Autenticação |
|---|---|---|---|---|
| GET | `/` | Página inicial da API | 200 | Não |
| POST | `/login` | Autentica o usuário e devolve o token JWT | 200 | Não |
| GET | `/projetos` | Lista todos os projetos | 200 | Não |
| GET | `/projetos/{id}` | Busca um projeto pelo ID | 200 | Não |
| POST | `/projetos` | Cadastra um novo projeto | 201 | **Sim** |
| PUT | `/projetos/{id}` | Atualiza todos os dados de um projeto | 200 | **Sim** |
| PATCH | `/projetos/{id}` | Atualiza só os campos enviados de um projeto | 200 | **Sim** |
| DELETE | `/projetos/{id}` | Remove um projeto | 204 | **Sim** |

### Códigos de status retornados

- `200 OK`: consulta, login ou atualização realizada com sucesso
- `201 Created`: projeto cadastrado com sucesso
- `204 No Content`: projeto deletado com sucesso
- `401 Unauthorized`: login inválido ou token ausente/inválido nas rotas protegidas
- `404 Not Found`: projeto com o ID informado não existe
- `422 Unprocessable Entity`: dados de entrada inválidos (validação do Pydantic)

### Exemplo de corpo (POST e PUT)

```json
{
  "nome_do_projeto": "Sistema de Biblioteca",
  "area": "Educação",
  "status": false
}
```

No PATCH, envie somente o campo que deseja alterar, por exemplo `{ "status": true }`.

## Autenticação (JWT)

As consultas (GET) são públicas. As operações de escrita (POST, PUT, PATCH e DELETE) exigem um **token JWT** válido, com validade de 30 minutos. A exclusão de projetos (DELETE), a operação mais sensível, está entre as protegidas.

### No Swagger (/docs)

1. Clique no botão **Authorize** (canto superior direito).
2. Informe **username**: `email@sp.br` e **password**: `1234`.
3. Clique em **Authorize** e depois em **Close**. O Swagger passa a enviar o token automaticamente nas rotas protegidas.

### No requests.http (REST Client)

1. Execute a requisição nomeada `login` (ela usa o formulário `username=email@sp.br&password=1234`).
2. As requisições de escrita já estão escritas com o cabeçalho `Authorization: Bearer {{login.response.body.$.access_token}}`, ou seja, reaproveitam o token da resposta do login automaticamente.

### Senhas

As senhas **não** são gravadas em texto puro: o banco guarda apenas o **hash SHA-256** da senha (funções `gerar_hash_senha` e `verificar_senha` em `app/security.py`). A chave secreta do JWT está no código apenas para fins didáticos; em um projeto real ela ficaria em variável de ambiente.

## Dados iniciais (seed)

Na primeira execução, se o banco estiver vazio, a API cadastra automaticamente:

- **Usuário de teste:** e-mail `email@sp.br`, senha `1234` (o mesmo usuário do arquivo `db.sql` fornecido pelo professor)
- **Projeto 1:** "Portal do Aluno", área "Educação", status `false`
- **Projeto 2:** "Aplicativo de Vendas", área "Comércio", status `true`

## Banco de dados

O projeto executável usa **SQLite** por meio do **SQLAlchemy**: o banco é o arquivo `exoapi.db`, criado na raiz do projeto, com as tabelas `projetos` e `usuarios` definidas em `app/models.py`. Diferente de uma lista em memória, os dados **persistem** entre execuções: desligar e ligar a API não apaga os cadastros.

Os arquivos SQL na raiz mostram a mesma estrutura no **SQL Server**, que é o banco da situação de aprendizagem:

- **`db.sql`**: arquivo fornecido pelo professor, com a estrutura de referência (banco Chapter, tabelas Livros e Usuarios).
- **`script_banco_exoapi.sql`**: a mesma estrutura adaptada para a ExoApi no SQL Server: cria o banco `ExoApi` e as tabelas `Projetos` e `Usuarios`, insere o usuário de teste e os dois projetos de exemplo.

As tabelas espelham umas às outras: `Projetos` tem `Id`, `NomeDoProjeto`, `Area` e `Status`; `Usuarios` tem `Id`, `Email` e `Senha`. Para apontar a API para o SQL Server, basta trocar a URL do `engine` em `app/database.py` pela string de conexão do SQL Server: todo o restante do código (models, repositories e routers) continua igual.

## Como cada requisito da atividade foi atendido

| Requisito da atividade | Onde está implementado |
|---|---|
| CRUD de projetos (consulta, cadastro, atualização e exclusão) | `app/routers/projetos.py` com GET, POST, PUT, PATCH e DELETE |
| Métodos HTTP e códigos de status adequados | 200, 201, 204, 401, 404 e 422 definidos explicitamente nos endpoints |
| Tratamento de exceções e erros | `HTTPException` 404 para projeto inexistente, 401 para credenciais/token inválidos e validação automática do Pydantic (422) |
| Autenticação e autorização | JWT (PyJWT) em `app/security.py`; dependência `get_usuario_atual` protege POST, PUT, PATCH e DELETE, em especial a exclusão |
| Persistência em banco de dados | SQLAlchemy + SQLite em `app/database.py` e `app/models.py`, com tabelas espelhando o `db.sql` |
| Arquitetura organizada em camadas | `routers` (rotas) → `repositories` (acesso a dados) → `models`/`schemas` (entidades e validação) |
| Documentação da API | Swagger automático em `/docs`, com botão Authorize para o token |
| Segurança no armazenamento da senha | Hash SHA-256 em `app/security.py`; o banco guarda apenas o hash |

## Roteiro de demonstração

1. Suba a API com `python -m uvicorn app.main:app --reload` e abra http://localhost:8000/docs.
2. Faça `GET /projetos` e veja os dois projetos de exemplo já cadastrados.
3. Tente `POST /projetos` **sem** se autenticar: a resposta é **401**.
4. Faça login no botão **Authorize** com `email@sp.br` / `1234`.
5. Repita o `POST /projetos` com um projeto novo: agora a resposta é **201** e o projeto aparece na listagem.
6. Use o `PUT /projetos/{id}` para alterar todos os dados do projeto e o `PATCH /projetos/{id}` enviando só `{ "status": true }` para mudar apenas o status.
7. Faça `GET /projetos/999`: a resposta é **404**, com a mensagem "Projeto com ID 999 não encontrado.".
8. Faça `DELETE /projetos/{id}` de um projeto: a resposta é **204** e ele some da listagem.
9. Repita os mesmos testes pelo arquivo `requests.http` no VS Code, usando a extensão REST Client.

## Estrutura do projeto

```
exoapi/
├── app/
│   ├── __init__.py
│   ├── main.py               # Cria o app FastAPI, as tabelas e os dados iniciais
│   ├── database.py           # Conexão com o banco (SQLAlchemy/SQLite) e get_db
│   ├── models.py             # Tabelas Projeto e Usuario (SQLAlchemy)
│   ├── schemas.py            # Modelos Pydantic de entrada e saída
│   ├── security.py           # Hash de senha e autenticação JWT
│   ├── repositories.py       # Camada de acesso a dados (Projeto e Usuario)
│   └── routers/
│       ├── __init__.py
│       ├── login.py          # POST /login (formulário OAuth2, devolve o token)
│       └── projetos.py       # CRUD de projetos
├── .vscode/
│   ├── launch.json           # Depuração: "Executar ExoApi (FastAPI)"
│   └── extensions.json       # Extensões recomendadas
├── db.sql                    # Script fornecido pelo professor (referência)
├── script_banco_exoapi.sql   # Estrutura da ExoApi no SQL Server
├── requests.http             # Testes dos endpoints (REST Client)
├── requirements.txt          # Dependências do projeto
└── README.md
```
