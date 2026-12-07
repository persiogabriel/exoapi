"""Camada de acesso a dados (repositories).

Os routers não falam direto com o banco: toda consulta e gravação passa
por estas classes, o que mantém o projeto organizado em camadas.
"""

from typing import List, Optional

from sqlalchemy.orm import Session

from app import models, schemas
from app.security import gerar_hash_senha, verificar_senha


class ProjetoRepository:
    """Operações de banco de dados da entidade Projeto."""

    @staticmethod
    def listar(db: Session) -> List[models.Projeto]:
        return db.query(models.Projeto).order_by(models.Projeto.id).all()

    @staticmethod
    def buscar_por_id(db: Session, projeto_id: int) -> Optional[models.Projeto]:
        return db.query(models.Projeto).filter(models.Projeto.id == projeto_id).first()

    @staticmethod
    def cadastrar(db: Session, dados: schemas.ProjetoCreate) -> models.Projeto:
        projeto = models.Projeto(**dados.model_dump())
        db.add(projeto)
        db.commit()
        db.refresh(projeto)
        return projeto

    @staticmethod
    def atualizar(
        db: Session, projeto: models.Projeto, dados: schemas.ProjetoUpdate
    ) -> models.Projeto:
        for campo, valor in dados.model_dump().items():
            setattr(projeto, campo, valor)
        db.commit()
        db.refresh(projeto)
        return projeto

    @staticmethod
    def atualizar_parcial(
        db: Session, projeto: models.Projeto, dados: schemas.ProjetoPatch
    ) -> models.Projeto:
        # exclude_unset=True: altera somente os campos enviados na requisição
        for campo, valor in dados.model_dump(exclude_unset=True).items():
            setattr(projeto, campo, valor)
        db.commit()
        db.refresh(projeto)
        return projeto

    @staticmethod
    def deletar(db: Session, projeto: models.Projeto) -> None:
        db.delete(projeto)
        db.commit()


class UsuarioRepository:
    """Operações de banco de dados da entidade Usuario."""

    @staticmethod
    def buscar_por_email(db: Session, email: str) -> Optional[models.Usuario]:
        return db.query(models.Usuario).filter(models.Usuario.email == email).first()

    @staticmethod
    def criar(db: Session, email: str, senha: str) -> models.Usuario:
        """Cria um usuário guardando apenas o hash da senha."""
        usuario = models.Usuario(email=email, senha=gerar_hash_senha(senha))
        db.add(usuario)
        db.commit()
        db.refresh(usuario)
        return usuario

    @staticmethod
    def autenticar(db: Session, email: str, senha: str) -> Optional[models.Usuario]:
        """Devolve o usuário se e-mail e senha conferirem; caso contrário, None."""
        usuario = UsuarioRepository.buscar_por_email(db, email)
        if usuario is None:
            return None
        if not verificar_senha(senha, usuario.senha):
            return None
        return usuario
