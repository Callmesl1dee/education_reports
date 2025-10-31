"""
Интеграционные тесты
"""
import pytest
from app import db
from app.models import Review, Batch, Report
from app.generator import ReviewGenerator
from app.analyzer import ReviewAnalyzer
from app.metrics import MetricsCalculator
from app.reports import ReportGenerator


class TestIntegration:
    """Интеграционные тесты полного цикла"""
    
    def test_full_review_cycle(self, app):
        """Тест полного цикла: генерация -> анализ -> метрики"""
        with app.app_context():
            # Генерация отзывов
            generator = ReviewGenerator()
            batch = generator.generate_batch(count=50, auto_analyze=True)
            
            assert batch is not None
            assert batch.review_count == 50
            
            # Проверка, что отзывы созданы
            reviews = Review.query.filter_by(batch_id=batch.id).all()
            assert len(reviews) == 50
            
            # Проверка, что все отзывы проанализированы
            for review in reviews:
                assert review.sentiment is not None
                assert review.criticality is not None
            
            # Расчет метрик
            calculator = MetricsCalculator()
            metrics = calculator.get_all_metrics(batch.id)
            
            assert metrics['total_reviews'] == 50
            assert 0 <= metrics['average_rating'] <= 5
            assert 0 <= metrics['csat'] <= 100
    
    def test_batch_analysis_workflow(self, app):
        """Тест рабочего процесса анализа батча"""
        with app.app_context():
            # Создание батча без автоанализа
            generator = ReviewGenerator()
            batch = generator.generate_batch(count=30, auto_analyze=False)
            
            # Проверка, что отзывы не проанализированы
            reviews = Review.query.filter_by(batch_id=batch.id).all()
            assert all(r.sentiment is None for r in reviews)
            
            # Ручной анализ
            analyzer = ReviewAnalyzer()
            result = analyzer.analyze_batch(batch.id)
            
            assert result['success'] is True
            assert result['analyzed_count'] == 30
            
            # Проверка, что все отзывы теперь проанализированы
            reviews = Review.query.filter_by(batch_id=batch.id).all()
            assert all(r.sentiment is not None for r in reviews)
    
    def test_metrics_calculation(self, app):
        """Тест расчета метрик"""
        with app.app_context():
            # Генерация тестовых данных
            batch = Batch(id='test-metrics-integration', review_count=10)
            db.session.add(batch)
            
            # Создание отзывов с известными параметрами
            for i in range(10):
                rating = 5 if i < 5 else 3 if i < 8 else 1
                sentiment = 'positive' if rating >= 4 else 'neutral' if rating == 3 else 'negative'
                
                review = Review(
                    text=f'Test review {i}',
                    rating=rating,
                    sentiment=sentiment,
                    aspect='товар',
                    criticality='low' if sentiment == 'positive' else 'medium',
                    batch_id='test-metrics-integration'
                )
                db.session.add(review)
            
            db.session.commit()
            
            # Расчет метрик
            calculator = MetricsCalculator()
            metrics = calculator.get_all_metrics('test-metrics-integration')
            
            # Проверка метрик
            assert metrics['total_reviews'] == 10
            assert metrics['sentiment_distribution']['positive'] == 5
            assert metrics['sentiment_distribution']['neutral'] == 3
            assert metrics['sentiment_distribution']['negative'] == 2
    
    def test_report_generation(self, app):
        """Тест генерации отчета"""
        with app.app_context():
            # Генерация данных
            generator = ReviewGenerator()
            batch = generator.generate_batch(count=20, auto_analyze=True)
            
            # Генерация отчета
            report_gen = ReportGenerator()
            
            # Текстовое резюме
            summary = report_gen.generate_text_summary(batch.id)
            assert len(summary) > 0
            assert batch.id in summary
            
            # PDF отчет
            filepath = report_gen.generate_pdf_report(batch.id)
            assert filepath is not None
            
            # Проверка, что отчет сохранен в БД
            reports = Report.query.all()
            assert len(reports) > 0
            
            # Проверка, что последний отчет содержит наш batch_id
            last_report = reports[-1]
            assert last_report.title is not None
            assert batch.id in last_report.batch_ids
    
    def test_multiple_batches(self, app):
        """Тест работы с несколькими батчами"""
        with app.app_context():
            generator = ReviewGenerator()
            
            # Создание нескольких батчей с явными ID
            batch1 = generator.generate_batch(count=30, batch_id='test-multi-batch-1')
            batch2 = generator.generate_batch(count=40, batch_id='test-multi-batch-2')
            
            # Проверка метрик для каждого батча
            calculator = MetricsCalculator()
            
            metrics1 = calculator.get_all_metrics(batch1.id)
            metrics2 = calculator.get_all_metrics(batch2.id)
            
            assert metrics1['total_reviews'] == 30
            assert metrics2['total_reviews'] == 40
            
            # Общие метрики
            all_metrics = calculator.get_all_metrics()
            assert all_metrics['total_reviews'] >= 70
    
    def test_rating_distribution_accuracy(self, app):
        """Тест точности распределения оценок"""
        with app.app_context():
            # Генерация большого батча для проверки распределения
            generator = ReviewGenerator()
            batch = generator.generate_batch(count=200)
            
            calculator = MetricsCalculator()
            dist = calculator.get_rating_distribution(batch.id)
            
            # Проверка, что все оценки от 1 до 5 присутствуют
            for rating in range(1, 6):
                assert rating in dist
                assert dist[rating] > 0
            
            # Проверка общего количества
            total = sum(dist.values())
            assert total == 200
    
    def test_sentiment_analysis_consistency(self, app):
        """Тест согласованности анализа тональности"""
        with app.app_context():
            generator = ReviewGenerator()
            batch = generator.generate_batch(count=100, auto_analyze=True)
            
            calculator = MetricsCalculator()
            sent_dist = calculator.get_sentiment_distribution(batch.id)
            
            # Проверка, что все категории присутствуют
            assert 'positive' in sent_dist
            assert 'neutral' in sent_dist
            assert 'negative' in sent_dist
            
            # Проверка процентов
            total_percent = (
                sent_dist['positive_percent'] +
                sent_dist['neutral_percent'] +
                sent_dist['negative_percent']
            )
            assert 99 <= total_percent <= 101  # Допуск на округление
    
    def test_api_workflow(self, client, app):
        """Тест API рабочего процесса"""
        with app.app_context():
            # Проверка health endpoint
            response = client.get('/api/health')
            assert response.status_code == 200
            
            # Генерация отзывов через API
            response = client.post('/api/generate', json={'count': 50})
            assert response.status_code == 201
            data = response.get_json()
            assert data['success'] is True
            batch_id = data['batch_id']
            
            # Получение метрик
            response = client.get(f'/api/metrics?batch_id={batch_id}')
            assert response.status_code == 200
            metrics = response.get_json()
            assert metrics['total_reviews'] == 50
            
            # Получение отзывов
            response = client.get('/api/reviews')
            assert response.status_code == 200
            data = response.get_json()
            assert 'reviews' in data
            assert len(data['reviews']) > 0
