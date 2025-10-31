"""
Точка входа приложения
"""
import os
from app import create_app

# Получение режима конфигурации из переменной окружения
config_name = os.getenv('FLASK_ENV', 'development')

# Создание приложения
app = create_app(config_name)

if __name__ == '__main__':
    # Запуск приложения
    app.run(
        host=app.config['HOST'],
        port=app.config['PORT'],
        debug=app.config['DEBUG']
    )
