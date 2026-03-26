from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from config import config

# Creamos el "motor" que se conectará a la base de datos
engine = create_engine(
    config.DATABASE_URL,
    pool_pre_ping=True,
    future=True,
)

# Creamos una fábrica de "sesiones" (conversaciones) con la base de datos
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
