"""
Инициализация Flask приложения
"""
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import logging
from logging.handlers import RotatingFileHandler
import os

# Инициализация расширений
db = SQLAlchemy()


def create_app(config_name='development'):
    """
    Фабрика приложения Flask
    
    Args:
        config_name: Название конфигурации ('development', 'testing', 'production')
    
    Returns:
        Flask: Настроенное приложение Flask
    """
    app = Flask(__name__)
    
    # Загрузка конфигурации
    from config import config
    app.config.from_object(config[config_name])
    
    # Создание необходимых директорий
    os.makedirs('data', exist_ok=True)
    os.makedirs('logs', exist_ok=True)
    
    # Инициализация расширений
    db.init_app(app)
    
    # Настройка логирования
    setup_logging(app)
    
    # Регистрация blueprints
    with app.app_context():
        from app import routes
        app.register_blueprint(routes.main_bp)
        app.register_blueprint(routes.api_bp)
        
        # Создание таблиц БД
        from app import models
        db.create_all()
        
        app.logger.info('Приложение инициализировано')
    
    return app


def setup_logging(app):
    """
    Настройка логирования приложения
    
    Args:
        app: Flask приложение
    """
    if not app.debug and not app.testing:
        # Создание директории для логов
        if not os.path.exists('logs'):
            os.mkdir('logs')
        
        # Настройка файлового обработчика
        file_handler = RotatingFileHandler(
            'logs/app.log',
            maxBytes=10240000,  # 10MB
            backupCount=10
        )
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)
        
        app.logger.setLevel(logging.INFO)
        app.logger.info('Система анализа отзывов запущена')
