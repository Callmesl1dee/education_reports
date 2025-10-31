"""
Расчет метрик удовлетворенности клиентов
"""
from sqlalchemy import func
from app import db
from app.models import Review, Batch


class MetricsCalculator:
    """Калькулятор метрик удовлетворенности"""
    
    def __init__(self):
        """Инициализация калькулятора"""
        pass
    
    def get_total_reviews(self, batch_id=None):
        """
        Получение общего количества отзывов
        
        Args:
            batch_id: ID батча (если None, считаются все отзывы)
        
        Returns:
            int: Количество отзывов
        """
        query = Review.query
        if batch_id:
            query = query.filter_by(batch_id=batch_id)
        return query.count()
    
    def get_average_rating(self, batch_id=None):
        """
        Расчет средней оценки
        
        Args:
            batch_id: ID батча (если None, считаются все отзывы)
        
        Returns:
            float: Средняя оценка
        """
        query = Review.query
        if batch_id:
            query = query.filter_by(batch_id=batch_id)
        
        result = query.with_entities(func.avg(Review.rating)).scalar()
        return round(result, 2) if result else 0.0
    
    def get_csat(self, batch_id=None):
        """
        Расчет CSAT (Customer Satisfaction Score)
        Процент отзывов с оценкой 4-5
        
        Args:
            batch_id: ID батча (если None, считаются все отзывы)
        
        Returns:
            float: CSAT в процентах
        """
        query = Review.query
        if batch_id:
            query = query.filter_by(batch_id=batch_id)
        
        total = query.count()
        if total == 0:
            return 0.0
        
        satisfied = query.filter(Review.rating >= 4).count()
        return round((satisfied / total) * 100, 1)
    
    def get_sentiment_distribution(self, batch_id=None):
        """
        Распределение по тональности
        
        Args:
            batch_id: ID батча (если None, считаются все отзывы)
        
        Returns:
            dict: Распределение по тональности
        """
        query = Review.query
        if batch_id:
            query = query.filter_by(batch_id=batch_id)
        
        total = query.count()
        if total == 0:
            return {
                'positive': 0,
                'neutral': 0,
                'negative': 0,
                'positive_percent': 0.0,
                'neutral_percent': 0.0,
                'negative_percent': 0.0
            }
        
        positive = query.filter_by(sentiment='positive').count()
        neutral = query.filter_by(sentiment='neutral').count()
        negative = query.filter_by(sentiment='negative').count()
        
        return {
            'positive': positive,
            'neutral': neutral,
            'negative': negative,
            'positive_percent': round((positive / total) * 100, 1),
            'neutral_percent': round((neutral / total) * 100, 1),
            'negative_percent': round((negative / total) * 100, 1)
        }
    
    def get_aspect_distribution(self, batch_id=None):
        """
        Распределение по темам/аспектам
        
        Args:
            batch_id: ID батча (если None, считаются все отзывы)
        
        Returns:
            dict: Распределение по аспектам
        """
        query = Review.query
        if batch_id:
            query = query.filter_by(batch_id=batch_id)
        
        # Группировка по аспектам
        result = query.with_entities(
            Review.aspect,
            func.count(Review.id).label('count')
        ).group_by(Review.aspect).all()
        
        return {aspect: count for aspect, count in result}
    
    def get_rating_distribution(self, batch_id=None):
        """
        Распределение по оценкам
        
        Args:
            batch_id: ID батча (если None, считаются все отзывы)
        
        Returns:
            dict: Распределение по оценкам (1-5)
        """
        query = Review.query
        if batch_id:
            query = query.filter_by(batch_id=batch_id)
        
        # Группировка по оценкам
        result = query.with_entities(
            Review.rating,
            func.count(Review.id).label('count')
        ).group_by(Review.rating).all()
        
        # Заполняем все оценки от 1 до 5
        distribution = {i: 0 for i in range(1, 6)}
        for rating, count in result:
            distribution[rating] = count
        
        return distribution
    
    def get_top_issues(self, limit=5, batch_id=None):
        """
        Топ проблем (негативные отзывы по темам)
        
        Args:
            limit: Количество проблем в топе
            batch_id: ID батча (если None, считаются все отзывы)
        
        Returns:
            list: Список проблем с количеством
        """
        query = Review.query.filter_by(sentiment='negative')
        if batch_id:
            query = query.filter_by(batch_id=batch_id)
        
        # Группировка по аспектам
        result = query.with_entities(
            Review.aspect,
            func.count(Review.id).label('count')
        ).group_by(Review.aspect).order_by(func.count(Review.id).desc()).limit(limit).all()
        
        return [{'aspect': aspect, 'count': count} for aspect, count in result]
    
    def get_criticality_distribution(self, batch_id=None):
        """
        Распределение по критичности
        
        Args:
            batch_id: ID батча (если None, считаются все отзывы)
        
        Returns:
            dict: Распределение по критичности
        """
        query = Review.query
        if batch_id:
            query = query.filter_by(batch_id=batch_id)
        
        total = query.count()
        if total == 0:
            return {
                'low': 0,
                'medium': 0,
                'high': 0
            }
        
        low = query.filter_by(criticality='low').count()
        medium = query.filter_by(criticality='medium').count()
        high = query.filter_by(criticality='high').count()
        
        return {
            'low': low,
            'medium': medium,
            'high': high
        }
    
    def get_all_metrics(self, batch_id=None):
        """
        Получение всех метрик сразу
        
        Args:
            batch_id: ID батча (если None, считаются все отзывы)
        
        Returns:
            dict: Все метрики
        """
        return {
            'total_reviews': self.get_total_reviews(batch_id),
            'average_rating': self.get_average_rating(batch_id),
            'csat': self.get_csat(batch_id),
            'sentiment_distribution': self.get_sentiment_distribution(batch_id),
            'aspect_distribution': self.get_aspect_distribution(batch_id),
            'rating_distribution': self.get_rating_distribution(batch_id),
            'top_issues': self.get_top_issues(batch_id=batch_id),
            'criticality_distribution': self.get_criticality_distribution(batch_id)
        }
    
    def compare_batches(self, batch_id1, batch_id2):
        """
        Сравнение двух батчей
        
        Args:
            batch_id1: ID первого батча
            batch_id2: ID второго батча
        
        Returns:
            dict: Сравнение метрик
        """
        metrics1 = self.get_all_metrics(batch_id1)
        metrics2 = self.get_all_metrics(batch_id2)
        
        return {
            'batch1': {
                'id': batch_id1,
                'metrics': metrics1
            },
            'batch2': {
                'id': batch_id2,
                'metrics': metrics2
            },
            'comparison': {
                'rating_diff': metrics2['average_rating'] - metrics1['average_rating'],
                'csat_diff': metrics2['csat'] - metrics1['csat']
            }
        }
