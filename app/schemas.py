from typing import Optional

from pydantic import BaseModel, Field


# ---------- Projeto ----------

class ProjetoBase(BaseModel):
    nome_do_projeto: str = Field(
        ...,
        min_length=1,
        max_length=150,
        description="Nome do projeto.",
        examples=["Portal do Aluno"],
    )
    area: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Área do projeto.",
        examples=["Educação"],
    )
    status: bool = Field(
        False,
        description="Situação do projeto: True = ativo/concluído, False = inativo/em andamento.",
    )


class ProjetoCreate(ProjetoBase):
    """Dados necessários para cadastrar um projeto."""
    pass


class ProjetoUpdate(ProjetoBase):
    """Dados para atualizar um projeto por completo (PUT)."""
    pass


class ProjetoPatch(BaseModel):
    """Dados para atualização parcial de um projeto (PATCH): todos os campos são opcionais."""

    nome_do_projeto: Optional[str] = Field(
        None, min_length=1, max_length=150, description="Nome do projeto."
    )
    area: Optional[str] = Field(
        None, min_length=1, max_length=255, description="Área do projeto."
    )
    status: Optional[bool] = Field(None, description="Situação do projeto.")


class Projeto(ProjetoBase):
    """Projeto retornado pela API (inclui o id gerado pelo banco)."""

    id: int

    model_config = {"from_attributes": True}


# ---------- Autenticação ----------

class Token(BaseModel):
    access_token: str
    token_type: str
