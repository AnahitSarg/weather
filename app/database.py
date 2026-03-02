from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import Config
import logging

logger = logging.getLogger(__name__)

# Создание подключения к БД
engine = create_engine(Config.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def init_db():
    """Создание таблиц в базе данных"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info(f"База данных успешно инициализирована: {Config.DATABASE_URL}")
    except Exception as e:
        logger.error(f"Ошибка инициализации БД: {e}")
        raise

def get_db():
    """Получение сессии базы данных"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()