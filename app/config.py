import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # Настройки базы данных
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_PORT = os.getenv('DB_PORT', '5432')
    DB_NAME = os.getenv('DB_NAME', 'weather_db')
    DB_USER = os.getenv('DB_USER', 'weather_user')
    DB_PASSWORD = os.getenv('DB_PASSWORD', 'weather_password')

    # Настройки приложения
    FETCH_INTERVAL = int(os.getenv('FETCH_INTERVAL_MINUTES', 5))
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

    # URL для подключения к БД
    DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"