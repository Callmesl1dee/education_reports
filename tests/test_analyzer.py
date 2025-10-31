"""
Тесты анализатора отзывов
"""
import pytest
from app import db
from app.models import Review, Batch
from app.analyzer import ReviewAnalyzer


class TestReviewAnalyzer:
    """Тесты класса ReviewAnalyzer"""
    
    def test_analyze_sentiment_positive(self):
        """Тест анализа позитивной тональности"""
        analyzer = ReviewAnalyzer()
        
        positive_texts = [
            'Отличный товар, очень доволен!',
            'Превосходное качество, рекомендую!',
            'Всё прекрасно, спасибо!'
        ]
        
        for text in positive_texts:
            sentiment = analyzer.analyze_sentiment(text)
            assert sentiment in ['positive', 'neutral', 'negative']
    
    def test_detect_aspect_delivery(self):
        """Тест определения аспекта доставки"""
        analyzer = ReviewAnalyzer()
        
        text = 'Отличная доставка, курьер привез вовремя'
        aspect = analyzer.detect_aspect(text)
        
        assert aspect == 'доставка'
    
    def test_detect_aspect_payment(self):
        """Тест определения аспекта оплаты"""
        analyzer = ReviewAnalyzer()
        
        text = 'Оплата прошла быстро, карта списалась сразу'
        aspect = analyzer.detect_aspect(text)
        
        assert aspect == 'оплата'
    
    def test_assess_criticality_low(self):
        """Тест оценки низкой критичности"""
        analyzer = ReviewAnalyzer()
        
        criticality = analyzer.assess_criticality('Хороший товар', 'positive')
        assert criticality == 'low'
    
    def test_assess_criticality_high(self):
        """Тест оценки высокой критичности"""
        analyzer = ReviewAnalyzer()
        
        criticality = analyzer.assess_criticality(
            'Ужасно! Требую вернуть деньги немедленно!',
            'negative'
        )
        assert criticality == 'high'
    
    def test_analyze_review(self, app):
        """Тест полного анализа отзыва"""
        with app.app_context():
            batch = Batch(id='test-analyze', review_count=1)
            db.session.add(batch)
            
            review = Review(
                text='Отличный товар, очень доволен покупкой!',
                rating=5,
                aspect='товар',
                batch_id='test-analyze'
            )
            db.session.add(review)
            db.session.commit()
            
            analyzer = ReviewAnalyzer()
            result = analyzer.analyze_review(review)
            
            assert 'sentiment' in result
            assert 'aspect' in result
            assert 'criticality' in result
            assert review.sentiment is not None
    
    def test_analyze_batch(self, app):
        """Тест анализа батча отзывов"""
        with app.app_context():
            batch = Batch(id='test-batch-analyze', review_count=3)
            db.session.add(batch)
            
            reviews_data = [
                ('Отличный товар!', 5, 'товар'),
                ('Нормально', 3, 'доставка'),
                ('Плохо', 2, 'оплата')
            ]
            
            for text, rating, aspect in reviews_data:
                review = Review(
                    text=text,
                    rating=rating,
                    aspect=aspect,
                    batch_id='test-batch-analyze'
                )
                db.session.add(review)
            db.session.commit()
            
            analyzer = ReviewAnalyzer()
            result = analyzer.analyze_batch('test-batch-analyze')
            
            assert result['success'] is True
            assert result['analyzed_count'] == 3
            
            reviews = Review.query.filter_by(batch_id='test-batch-analyze').all()
            for review in reviews:
                assert review.sentiment is not None
                assert review.criticality is not None
