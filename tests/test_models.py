"""
Тесты моделей базы данных
"""
import pytest
from datetime import datetime
from app import db
from app.models import Review, Batch, Report
import json


class TestBatchModel:
    """Тесты модели Batch"""
    
    def test_create_batch(self, app):
        """Тест создания батча"""
        with app.app_context():
            batch = Batch(id='batch-001', review_count=100)
            db.session.add(batch)
            db.session.commit()
            
            assert batch.id == 'batch-001'
            assert batch.review_count == 100
            assert batch.generated_at is not None
            assert batch.analyzed_at is None
    
    def test_batch_to_dict(self, app, sample_batch):
        """Тест преобразования батча в словарь"""
        with app.app_context():
            batch_dict = sample_batch.to_dict()
            
            assert batch_dict['id'] == 'test-batch-001'
            assert batch_dict['review_count'] == 0
            assert 'generated_at' in batch_dict
    
    def test_batch_reviews_relationship(self, app, sample_batch):
        """Тест связи батча с отзывами"""
        with app.app_context():
            review1 = Review(
                text='Отзыв 1',
                rating=5,
                aspect='товар',
                batch_id=sample_batch.id
            )
            review2 = Review(
                text='Отзыв 2',
                rating=4,
                aspect='доставка',
                batch_id=sample_batch.id
            )
            db.session.add_all([review1, review2])
            db.session.commit()
            
            batch = Batch.query.get('test-batch-001')
            assert len(batch.reviews) == 2


class TestReviewModel:
    """Тесты модели Review"""
    
    def test_create_review(self, app):
        """Тест создания отзыва"""
        with app.app_context():
            # Создаем батч
            batch = Batch(id='test-batch-002', review_count=1)
            db.session.add(batch)
            db.session.commit()
            
            # Создаем отзыв
            review = Review(
                text='Отличный товар!',
                rating=5,
                aspect='товар',
                sentiment='positive',
                criticality='low',
                batch_id='test-batch-002'
            )
            db.session.add(review)
            db.session.commit()
            
            assert review.id is not None
            assert review.text == 'Отличный товар!'
            assert review.rating == 5
            assert review.aspect == 'товар'
            assert review.sentiment == 'positive'
            assert review.criticality == 'low'
            assert review.created_at is not None
    
    def test_review_to_dict(self, app, sample_review):
        """Тест преобразования отзыва в словарь"""
        with app.app_context():
            review_dict = sample_review.to_dict()
            
            assert 'id' in review_dict
            assert review_dict['text'] == 'Отличный товар, очень доволен покупкой!'
            assert review_dict['rating'] == 5
            assert review_dict['aspect'] == 'товар'
            assert review_dict['sentiment'] == 'positive'
    
    def test_review_batch_relationship(self, app, sample_review):
        """Тест связи отзыва с батчем"""
        with app.app_context():
            review = Review.query.first()
            assert review.batch is not None
            assert review.batch.id == 'test-batch-review'


class TestReportModel:
    """Тесты модели Report"""
    
    def test_create_report(self, app):
        """Тест создания отчета"""
        with app.app_context():
            batch_ids = json.dumps(['batch-001', 'batch-002'])
            report = Report(
                title='Отчет за октябрь 2025',
                content='Содержание отчета...',
                batch_ids=batch_ids
            )
            db.session.add(report)
            db.session.commit()
            
            assert report.id is not None
            assert report.title == 'Отчет за октябрь 2025'
            assert report.content == 'Содержание отчета...'
            assert report.created_at is not None
    
    def test_report_to_dict(self, app):
        """Тест преобразования отчета в словарь"""
        with app.app_context():
            batch_ids = json.dumps(['batch-001', 'batch-002'])
            report = Report(
                title='Тестовый отчет',
                content='Содержание',
                batch_ids=batch_ids
            )
            db.session.add(report)
            db.session.commit()
            
            report_dict = report.to_dict()
            
            assert 'id' in report_dict
            assert report_dict['title'] == 'Тестовый отчет'
            assert isinstance(report_dict['batch_ids'], list)
            assert len(report_dict['batch_ids']) == 2


class TestDatabaseIntegrity:
    """Тесты целостности базы данных"""
    
    def test_cascade_delete(self, app):
        """Тест каскадного удаления"""
        with app.app_context():
            # Создаем батч
            batch = Batch(id='test-batch-cascade', review_count=3)
            db.session.add(batch)
            db.session.commit()
            
            # Создаем отзывы
            for i in range(3):
                review = Review(
                    text=f'Отзыв {i}',
                    rating=5,
                    aspect='товар',
                    batch_id='test-batch-cascade'
                )
                db.session.add(review)
            db.session.commit()
            
            # Проверяем, что отзывы созданы
            reviews_count = Review.query.filter_by(batch_id='test-batch-cascade').count()
            assert reviews_count == 3
            
            # Удаляем батч
            batch = Batch.query.get('test-batch-cascade')
            db.session.delete(batch)
            db.session.commit()
            
            # Проверяем, что отзывы тоже удалены
            reviews_count = Review.query.filter_by(batch_id='test-batch-cascade').count()
            assert reviews_count == 0
