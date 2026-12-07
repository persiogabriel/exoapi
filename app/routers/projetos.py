from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.repositories import ProjetoRepository
from app.security import get_usuario_atual

router = APIRouter(prefix="/projetos", tags=["Projetos"])


def _buscar_ou_404(db: Session, projeto_id: int) -> models.Projeto:
    """Busca o projeto ou lança o erro 404 usado por todos os endpoints."""
    projeto = ProjetoRepository.buscar_por_id(db, projeto_id)
    if projeto is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Projeto com ID {projeto_id} não encontrado.",
        )
    return projeto


@router.get(
    "",
    response_model=List[schemas.Projeto],
    status_code=status.HTTP_200_OK,
    summary="Listar projetos",
)
def listar_projetos(db: Session = Depends(get_db)):
    """Retorna todos os projetos cadastrados. Acesso público."""
    return ProjetoRepository.listar(db)


@router.get(
    "/{projeto_id}",
    response_model=schemas.Projeto,
    status_code=status.HTTP_200_OK,
    summary="Buscar projeto por ID",
)
def buscar_projeto(projeto_id: int, db: Session = Depends(get_db)):
    """Retorna um projeto pelo seu ID. Se não existir, devolve erro 404. Acesso público."""
    return _buscar_ou_404(db, projeto_id)


@router.post(
    "",
    response_model=schemas.Projeto,
    status_code=status.HTTP_201_CREATED,
    summary="Cadastrar projeto",
)
def cadastrar_projeto(
    dados: schemas.ProjetoCreate,
    db: Session = Depends(get_db),
    usuario_atual: models.Usuario = Depends(get_usuario_atual),
):
    """Cadastra um novo projeto. Requer autenticação (token JWT)."""
    return ProjetoRepository.cadastrar(db, dados)


@router.put(
    "/{projeto_id}",
    response_model=schemas.Projeto,
    status_code=status.HTTP_200_OK,
    summary="Atualizar projeto (completo)",
)
def atualizar_projeto(
    projeto_id: int,
    dados: schemas.ProjetoUpdate,
    db: Session = Depends(get_db),
    usuario_atual: models.Usuario = Depends(get_usuario_atual),
):
    """Atualiza todos os dados de um projeto. Requer autenticação (token JWT)."""
    projeto = _buscar_ou_404(db, projeto_id)
    return ProjetoRepository.atualizar(db, projeto, dados)


@router.patch(
    "/{projeto_id}",
    response_model=schemas.Projeto,
    status_code=status.HTTP_200_OK,
    summary="Atualizar projeto (parcial)",
)
def atualizar_projeto_parcial(
    projeto_id: int,
    dados: schemas.ProjetoPatch,
    db: Session = Depends(get_db),
    usuario_atual: models.Usuario = Depends(get_usuario_atual),
):
    """Atualiza somente os campos enviados de um projeto. Requer autenticação (token JWT)."""
    projeto = _buscar_ou_404(db, projeto_id)
    return ProjetoRepository.atualizar_parcial(db, projeto, dados)


@router.delete(
    "/{projeto_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Deletar projeto",
)
def deletar_projeto(
    projeto_id: int,
    db: Session = Depends(get_db),
    usuario_atual: models.Usuario = Depends(get_usuario_atual),
):
    """
    Remove um projeto do banco de dados.

    Operação protegida: só pode ser executada por usuário autenticado
    e autorizado (token JWT válido).
    """
    projeto = _buscar_ou_404(db, projeto_id)
    ProjetoRepository.deletar(db, projeto)
    return None
