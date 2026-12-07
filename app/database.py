from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Banco de dados SQLite local: o arquivo exoapi.db é criado automaticamente
# na raiz do projeto na primeira execução.
# Para usar o SQL Server (estrutura dos arquivos db.sql e script_banco_exoapi.sql),
# basta trocar a URL abaixo pela string de conexão do SQL Server.
SQLALCHEMY_DATABASE_URL = "sqlite:///./exoapi.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},  # necessário para o SQLite com FastAPI
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Dependência do FastAPI: abre uma sessão do banco e fecha ao final da requisição."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
