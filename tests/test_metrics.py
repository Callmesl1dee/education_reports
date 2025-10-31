"""
Тесты расчета метрик
"""
import pytest
from app import db
from app.models import Review, Batch
from app.metrics import MetricsCalculator


class TestMetricsCalculator:
    """Тесты класса MetricsCalculator"""
    
    @pytest.fixture
    def sample_data(self, app):
        """Создание тестовых данных"""
        with app.app_context():
            batch = Batch(id='test-metrics', review_count=10)
            db.session.add(batch)
            
            reviews_data = [
                (5, 'positive', 'товар', 'low'),
                (5, 'positive', 'доставка', 'low'),
                (4, 'positive', 'товар', 'low'),
                (4, 'positive', 'оплата', 'low'),
                (3, 'neutral', 'интерфейс', 'low'),
                (3, 'neutral', 'поддержка', 'low'),
                (2, 'negative', 'доставка', 'medium'),
                (2, 'negative', 'товар', 'medium'),
                (1, 'negative', 'оплата', 'high'),
                (1, 'negative', 'доставка', 'high'),
            ]
            
            for rating, sentiment, aspect, criticality in reviews_data:
                review = Review(
                    text=f'Тестовый отзыв {rating}',
                    rating=rating,
                    sentiment=sentiment,
                    aspect=aspect,
                    criticality=criticality,
                    batch_id='test-metrics'
                )
                db.session.add(review)
            
            db.session.commit()
            yield
    
    def test_get_total_reviews(self, app, sample_data):
        """Тест подсчета общего количества отзывов"""
        with app.app_context():
            calculator = MetricsCalculator()
            total = calculator.get_total_reviews('test-metrics')
            assert total == 10
    
    def test_get_average_rating(self, app, sample_data):
        """Тест расчета средней оценки"""
        with app.app_context():
            calculator = MetricsCalculator()
            avg = calculator.get_average_rating('test-metrics')
            # (5+5+4+4+3+3+2+2+1+1) / 10 = 3.0
            assert avg == 3.0
    
    def test_get_csat(self, app, sample_data):
        """Тест расчета CSAT"""
        with app.app_context():
            calculator = MetricsCalculator()
            csat = calculator.get_csat('test-metrics')
            # 4 отзыва с оценкой 4-5 из 10 = 40%
            assert csat == 40.0
    
    def test_get_sentiment_distribution(self, app, sample_data):
        """Тест распределения по тональности"""
        with app.app_context():
            calculator = MetricsCalculator()
            dist = calculator.get_sentiment_distribution('test-metrics')
            
            assert dist['positive'] == 4
            assert dist['neutral'] == 2
            assert dist['negative'] == 4
            assert dist['positive_percent'] == 40.0
            assert dist['neutral_percent'] == 20.0
            assert dist['negative_percent'] == 40.0
    
    def test_get_aspect_distribution(self, app, sample_data):
        """Тест распределения по аспектам"""
        with app.app_context():
            calculator = MetricsCalculator()
            dist = calculator.get_aspect_distribution('test-metrics')
            
            assert dist['товар'] == 3
            assert dist['доставка'] == 3
            assert dist['оплата'] == 2
    
    def test_get_rating_distribution(self, app, sample_data):
        """Тест распределения по оценкам"""
        with app.app_context():
            calculator = MetricsCalculator()
            dist = calculator.get_rating_distribution('test-metrics')
            
            assert dist[1] == 2
            assert dist[2] == 2
            assert dist[3] == 2
            assert dist[4] == 2
            assert dist[5] == 2
    
    def test_get_top_issues(self, app, sample_data):
        """Тест топ проблем"""
        with app.app_context():
            calculator = MetricsCalculator()
            issues = calculator.get_top_issues(limit=3, batch_id='test-metrics')
            
            assert len(issues) <= 3
            assert all('aspect' in issue and 'count' in issue for issue in issues)
    
    def test_get_all_metrics(self, app, sample_data):
        """Тест получения всех метрик"""
        with app.app_context():
            calculator = MetricsCalculator()
            metrics = calculator.get_all_metrics('test-metrics')
            
            assert 'total_reviews' in metrics
            assert 'average_rating' in metrics
            assert 'csat' in metrics
            assert 'sentiment_distribution' in metrics
            assert 'aspect_distribution' in metrics
            assert 'rating_distribution' in metrics
            assert 'top_issues' in metrics
            
            assert metrics['total_reviews'] == 10
            assert metrics['average_rating'] == 3.0
            assert metrics['csat'] == 40.0
