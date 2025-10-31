"""
Конфигурация приложения Flask
"""
import os
from dotenv import load_dotenv

# Загрузка переменных окружения из .env
load_dotenv()


class Config:
    """Базовая конфигурация приложения"""
    
    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    FLASK_APP = os.getenv('FLASK_APP', 'run.py')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    
    # Database
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    DATABASE_PATH = os.path.join(BASE_DIR, 'data', 'reviews.db')
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{DATABASE_PATH}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Generation settings
    MIN_REVIEWS_PER_BATCH = int(os.getenv('MIN_REVIEWS_PER_BATCH', 50))
    MAX_REVIEWS_PER_BATCH = int(os.getenv('MAX_REVIEWS_PER_BATCH', 250))
    DEFAULT_REVIEWS_COUNT = int(os.getenv('DEFAULT_REVIEWS_COUNT', 100))
    
    # Analysis settings
    SENTIMENT_MODEL = os.getenv('SENTIMENT_MODEL', 'dostoevsky')
    LANGUAGE = os.getenv('LANGUAGE', 'ru')
    
    # Server
    HOST = os.getenv('HOST', '127.0.0.1')
    PORT = int(os.getenv('PORT', 5000))


class DevelopmentConfig(Config):
    """Конфигурация для разработки"""
    DEBUG = True
    TESTING = False


class TestingConfig(Config):
    """Конфигурация для тестирования"""
    TESTING = True
    DEBUG = True
    # Используем in-memory БД для тестов
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'


class ProductionConfig(Config):
    """Конфигурация для продакшена"""
    DEBUG = False
    TESTING = False


# Словарь конфигураций
config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
