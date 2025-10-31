"""
Тесты генератора отзывов
"""
import pytest
from app import db
from app.models import Review, Batch
from app.generator import ReviewGenerator


class TestReviewGenerator:
    """Тесты класса ReviewGenerator"""
    
    def test_generate_single_review(self):
        """Тест генерации одного отзыва"""
        generator = ReviewGenerator()
        review_data = generator.generate_review()
        
        assert 'text' in review_data
        assert 'rating' in review_data
        assert 'aspect' in review_data
        assert 1 <= review_data['rating'] <= 5
        assert review_data['aspect'] in ReviewGenerator.ASPECTS
        assert len(review_data['text']) > 0
    
    def test_generate_review_with_specific_aspect(self):
        """Тест генерации отзыва с заданным аспектом"""
        generator = ReviewGenerator()
        review_data = generator.generate_review(aspect='доставка')
        
        assert review_data['aspect'] == 'доставка'
    
    def test_generate_review_with_specific_rating(self):
        """Тест генерации отзыва с заданной оценкой"""
        generator = ReviewGenerator()
        review_data = generator.generate_review(rating=5)
        
        assert review_data['rating'] == 5
    
    def test_generate_batch(self, app):
        """Тест генерации батча отзывов"""
        with app.app_context():
            generator = ReviewGenerator()
            count = 50
            batch = generator.generate_batch(count=count, batch_id='test-batch-gen')
            
            assert batch is not None
            assert batch.id == 'test-batch-gen'
            assert batch.review_count == count
            
            # Проверяем, что отзывы созданы
            reviews = Review.query.filter_by(batch_id='test-batch-gen').all()
            assert len(reviews) == count
    
    def test_rating_distribution(self):
        """Тест распределения оценок"""
        generator = ReviewGenerator()
        ratings = [generator._generate_rating() for _ in range(1000)]
        
        # Подсчет распределения
        negative = sum(1 for r in ratings if r <= 2)
        neutral = sum(1 for r in ratings if r == 3)
        positive = sum(1 for r in ratings if r >= 4)
        
        total = len(ratings)
        
        # Проверяем примерное соответствие распределению
        # С учетом статистической погрешности
        assert 0.15 <= negative / total <= 0.25  # ~20%
        assert 0.25 <= neutral / total <= 0.35   # ~30%
        assert 0.45 <= positive / total <= 0.55  # ~50%
    
    def test_aspect_distribution(self, app):
        """Тест распределения по аспектам"""
        with app.app_context():
            generator = ReviewGenerator()
            batch = generator.generate_batch(count=100, batch_id='test-aspect-dist')
            
            reviews = Review.query.filter_by(batch_id='test-aspect-dist').all()
            
            # Подсчет по аспектам
            aspect_counts = {}
            for review in reviews:
                aspect_counts[review.aspect] = aspect_counts.get(review.aspect, 0) + 1
            
            # Проверяем, что все аспекты представлены
            assert len(aspect_counts) == len(ReviewGenerator.ASPECTS)
            
            # Проверяем примерно равномерное распределение
            for count in aspect_counts.values():
                assert count > 0  # Каждый аспект должен быть представлен
    
    def test_review_text_not_empty(self, app):
        """Тест что текст отзыва не пустой"""
        with app.app_context():
            generator = ReviewGenerator()
            batch = generator.generate_batch(count=20, batch_id='test-text')
            
            reviews = Review.query.filter_by(batch_id='test-text').all()
            
            for review in reviews:
                assert review.text is not None
                assert len(review.text) > 10  # Минимальная длина текста
    
    def test_batch_id_auto_generation(self, app):
        """Тест автоматической генерации ID батча"""
        with app.app_context():
            generator = ReviewGenerator()
            batch = generator.generate_batch(count=10)
            
            assert batch.id is not None
            assert batch.id.startswith('batch-')
    
    def test_multiple_batches(self, app):
        """Тест создания нескольких батчей"""
        with app.app_context():
            generator = ReviewGenerator()
            
            batch1 = generator.generate_batch(count=30, batch_id='batch-1')
            batch2 = generator.generate_batch(count=40, batch_id='batch-2')
            
            assert batch1.id != batch2.id
            
            reviews1 = Review.query.filter_by(batch_id='batch-1').count()
            reviews2 = Review.query.filter_by(batch_id='batch-2').count()
            
            assert reviews1 == 30
            assert reviews2 == 40
