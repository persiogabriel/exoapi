from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app import schemas
from app.database import get_db
from app.repositories import UsuarioRepository
from app.security import criar_token_acesso

router = APIRouter(tags=["Login"])


@router.post(
    "/login",
    response_model=schemas.Token,
    status_code=status.HTTP_200_OK,
    summary="Realizar login",
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """
    Autentica o usuário e devolve o token JWT de acesso.

    No formulário OAuth2, o campo **username** recebe o e-mail do usuário
    e o campo **password** recebe a senha.

    Usuário de teste: `email@sp.br` / `1234`
    """
    # No padrão OAuth2, o campo "username" do formulário carrega o e-mail
    usuario = UsuarioRepository.autenticar(db, form_data.username, form_data.password)

    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou senha inválidos.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = criar_token_acesso(usuario.email)
    return {"access_token": token, "token_type": "bearer"}
