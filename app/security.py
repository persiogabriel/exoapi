"""Segurança da API: hash de senha e autenticação com token JWT."""

import hashlib
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Usuario

# ATENÇÃO: chave secreta apenas para fins DIDÁTICOS (atividade escolar).
# Em um projeto real, a chave ficaria em uma variável de ambiente e nunca no código.
SECRET_KEY = "exoapi-chave-secreta-didatica-senai-2026"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Esquema OAuth2: o token é obtido no endpoint POST /login (formulário)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


# ---------- Hash de senha ----------

def gerar_hash_senha(senha: str) -> str:
    """Gera o hash SHA-256 da senha, para não gravar a senha em texto puro no banco."""
    return hashlib.sha256(senha.encode("utf-8")).hexdigest()


def verificar_senha(senha_digitada: str, senha_hash: str) -> bool:
    """Compara o hash da senha digitada com o hash guardado no banco."""
    return gerar_hash_senha(senha_digitada) == senha_hash


# ---------- Token JWT ----------

def criar_token_acesso(email: str) -> str:
    """Cria um token JWT com o e-mail do usuário no campo 'sub' e validade de 30 minutos."""
    agora = datetime.now(timezone.utc)
    payload = {
        "sub": email,
        "iat": agora,
        "exp": agora + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def get_usuario_atual(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> Usuario:
    """Dependência que protege as rotas: valida o token e devolve o usuário autenticado.

    Qualquer problema (token ausente, inválido, expirado ou usuário inexistente)
    resulta em erro 401, como pede o padrão OAuth2/JWT.
    """
    excecao_nao_autorizado = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Não foi possível validar as credenciais.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str | None = payload.get("sub")
        if email is None:
            raise excecao_nao_autorizado
    except jwt.PyJWTError:
        raise excecao_nao_autorizado

    usuario = db.query(Usuario).filter(Usuario.email == email).first()
    if usuario is None:
        raise excecao_nao_autorizado

    return usuario
