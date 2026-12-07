from sqlalchemy import Boolean, Column, Integer, String

from app.database import Base


class Projeto(Base):
    """Tabela de projetos (espelha a tabela Projetos do db.sql)."""

    __tablename__ = "projetos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nome_do_projeto = Column(String(150), nullable=False)
    area = Column(String(255), nullable=True)
    status = Column(Boolean, default=False)


class Usuario(Base):
    """Tabela de usuários (espelha a tabela Usuarios do db.sql)."""

    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False)
    senha = Column(String(120), nullable=False)
