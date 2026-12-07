from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from app import models
from app.database import Base, SessionLocal, engine, get_db
from app.repositories import ProjetoRepository
from app.routers import login, projetos
from app.security import gerar_hash_senha

# Cria as tabelas no banco de dados, caso ainda não existam
Base.metadata.create_all(bind=engine)


def popular_banco_inicial() -> None:
    """Insere os dados iniciais (seed) quando o banco está vazio.

    Usuário de teste (o mesmo do db.sql): email@sp.br / 1234
    A senha é guardada como hash, nunca em texto puro.
    """
    db = SessionLocal()
    try:
        if db.query(models.Usuario).count() == 0:
            db.add(
                models.Usuario(
                    email="email@sp.br",
                    senha=gerar_hash_senha("1234"),
                )
            )

        if db.query(models.Projeto).count() == 0:
            db.add_all(
                [
                    models.Projeto(
                        nome_do_projeto="Portal do Aluno",
                        area="Educação",
                        status=False,
                    ),
                    models.Projeto(
                        nome_do_projeto="Aplicativo de Vendas",
                        area="Comércio",
                        status=True,
                    ),
                ]
            )

        db.commit()
    finally:
        db.close()


popular_banco_inicial()

app = FastAPI(
    title="ExoApi",
    description=(
        "API desenvolvida como atividade de entrega do SENAI para o gerenciamento "
        "de projetos do aplicativo ExoApi. Permite consultar, cadastrar, atualizar "
        "e excluir projetos, com autenticação JWT protegendo as operações de escrita."
    ),
    version="1.0.0",
)

app.include_router(login.router)
app.include_router(projetos.router)


@app.get("/", tags=["Raiz"], summary="Página inicial da API")
def raiz(db: Session = Depends(get_db)):
    """Endpoint raiz: mensagem de boas-vindas e o total de projetos cadastrados."""
    total = len(ProjetoRepository.listar(db))
    return {
        "mensagem": "Bem-vindo à ExoApi, a API de gerenciamento de projetos!",
        "documentacao": "/docs",
        "total_projetos": total,
    }
