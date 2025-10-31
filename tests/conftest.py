"""
Конфигурация pytest
"""
import pytest
from app import create_app, db
from app.models import Review, Batch, Report


@pytest.fixture
def app():
    """Создание тестового приложения"""
    app = create_app('testing')
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Тестовый клиент Flask"""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Тестовый CLI runner"""
    return app.test_cli_runner()


@pytest.fixture
def sample_batch(app):
    """Создание тестового батча"""
    with app.app_context():
        batch = Batch(id='test-batch-001', review_count=0)
        db.session.add(batch)
        db.session.commit()
        yield batch


@pytest.fixture
def sample_review(app):
    """Создание тестового отзыва"""
    with app.app_context():
        # Создаем батч
        batch = Batch(id='test-batch-review', review_count=1)
        db.session.add(batch)
        db.session.commit()
        
        # Создаем отзыв
        review = Review(
            text='Отличный товар, очень доволен покупкой!',
            rating=5,
            aspect='товар',
            sentiment='positive',
            criticality='low',
            batch_id='test-batch-review'
        )
        db.session.add(review)
        db.session.commit()
        yield review
