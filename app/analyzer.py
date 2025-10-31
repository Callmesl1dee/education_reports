"""
Анализатор отзывов
"""
from textblob import TextBlob
from datetime import datetime
from app import db
from app.models import Review, Batch


class ReviewAnalyzer:
    """Анализатор тональности и критичности отзывов"""
    
    # Ключевые слова для определения аспектов
    ASPECT_KEYWORDS = {
        'доставка': ['доставка', 'доставил', 'курьер', 'привез', 'пришел', 'получил', 'упаковка'],
        'оплата': ['оплата', 'оплатил', 'платеж', 'карта', 'деньги', 'списал', 'транзакция'],
        'интерфейс': ['интерфейс', 'сайт', 'приложение', 'дизайн', 'навигация', 'меню', 'кнопка'],
        'поддержка': ['поддержка', 'консультант', 'оператор', 'помощь', 'ответ', 'вопрос', 'обслуживание'],
        'товар': ['товар', 'продукт', 'качество', 'покупка', 'заказ', 'вещь', 'изделие']
    }
    
    # Слова, указывающие на высокую критичность
    CRITICAL_WORDS = [
        'ужасно', 'ужасный', 'кошмар', 'катастрофа', 'обман', 'мошенники',
        'верните', 'жалоба', 'суд', 'прокуратура', 'роспотребнадзор',
        'немедленно', 'срочно', 'требую', 'возмущен', 'скандал'
    ]
    
    # Слова средней критичности
    MEDIUM_CRITICAL_WORDS = [
        'плохо', 'проблема', 'недоволен', 'разочарован', 'жаль',
        'ожидал', 'хуже', 'не рекомендую', 'больше не', 'последний раз'
    ]
    
    def __init__(self):
        """Инициализация анализатора"""
        pass
    
    # Позитивные слова для русского языка
    POSITIVE_WORDS = [
        'отлично', 'отличный', 'прекрасно', 'прекрасный', 'замечательно', 'замечательный',
        'хорошо', 'хороший', 'супер', 'класс', 'молодцы', 'доволен', 'довольна',
        'рекомендую', 'понравилось', 'качественно', 'быстро', 'вежливо', 'профессионально',
        'спасибо', 'благодарю', 'удобно', 'комфортно', 'надежно', 'безопасно'
    ]
    
    # Негативные слова для русского языка
    NEGATIVE_WORDS = [
        'плохо', 'плохой', 'ужасно', 'ужасный', 'кошмар', 'разочарован', 'разочарована',
        'проблема', 'проблемы', 'недоволен', 'недовольна', 'обман', 'не рекомендую',
        'медленно', 'долго', 'сломалось', 'не работает', 'жалоба', 'возмущен', 'возмущена'
    ]
    
    def analyze_sentiment(self, text, rating=None):
        """
        Анализ тональности текста для русского языка
        
        Args:
            text: Текст отзыва
            rating: Оценка (опционально, помогает уточнить тональность)
        
        Returns:
            str: 'positive', 'neutral' или 'negative'
        """
        text_lower = text.lower()
        
        # Подсчет позитивных и негативных слов
        positive_count = sum(1 for word in self.POSITIVE_WORDS if word in text_lower)
        negative_count = sum(1 for word in self.NEGATIVE_WORDS if word in text_lower)
        
        # Если есть рейтинг, используем его как дополнительный фактор
        if rating is not None:
            if rating >= 4:
                # Высокие оценки - скорее позитивные
                if positive_count > 0 or negative_count == 0:
                    return 'positive'
                elif negative_count > positive_count:
                    return 'neutral'  # Смешанный отзыв
            elif rating <= 2:
                # Низкие оценки - скорее негативные
                if negative_count > 0 or positive_count == 0:
                    return 'negative'
                elif positive_count > negative_count:
                    return 'neutral'  # Смешанный отзыв
        
        # Анализ только по словам
        if positive_count > negative_count:
            return 'positive'
        elif negative_count > positive_count:
            return 'negative'
        else:
            # Если не удалось определить, используем рейтинг
            if rating is not None:
                if rating >= 4:
                    return 'positive'
                elif rating <= 2:
                    return 'negative'
            return 'neutral'
    
    def detect_aspect(self, text):
        """
        Определение аспекта (темы) отзыва
        
        Args:
            text: Текст отзыва
        
        Returns:
            str: Название аспекта
        """
        text_lower = text.lower()
        
        # Подсчет совпадений для каждого аспекта
        aspect_scores = {}
        for aspect, keywords in self.ASPECT_KEYWORDS.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            aspect_scores[aspect] = score
        
        # Возвращаем аспект с максимальным количеством совпадений
        if max(aspect_scores.values()) > 0:
            return max(aspect_scores, key=aspect_scores.get)
        
        # По умолчанию - товар
        return 'товар'
    
    def assess_criticality(self, text, sentiment):
        """
        Оценка критичности отзыва
        
        Args:
            text: Текст отзыва
            sentiment: Тональность отзыва
        
        Returns:
            str: 'low', 'medium' или 'high'
        """
        # Позитивные и нейтральные отзывы имеют низкую критичность
        if sentiment in ['positive', 'neutral']:
            return 'low'
        
        text_lower = text.lower()
        
        # Проверка на критические слова
        has_critical = any(word in text_lower for word in self.CRITICAL_WORDS)
        if has_critical:
            return 'high'
        
        # Проверка на слова средней критичности
        has_medium = any(word in text_lower for word in self.MEDIUM_CRITICAL_WORDS)
        if has_medium:
            return 'medium'
        
        return 'low'
    
    def analyze_review(self, review):
        """
        Полный анализ одного отзыва
        
        Args:
            review: Объект Review
        
        Returns:
            dict: Результаты анализа
        """
        sentiment = self.analyze_sentiment(review.text, review.rating)
        aspect = self.detect_aspect(review.text)
        criticality = self.assess_criticality(review.text, sentiment)
        
        # Обновляем отзыв
        review.sentiment = sentiment
        review.criticality = criticality
        # Аспект уже установлен при генерации, но можем переопределить
        # review.aspect = aspect
        
        return {
            'sentiment': sentiment,
            'aspect': aspect,
            'criticality': criticality
        }
    
    def analyze_batch(self, batch_id):
        """
        Анализ всех отзывов в батче
        
        Args:
            batch_id: ID батча
        
        Returns:
            dict: Статистика анализа
        """
        # Получаем все отзывы батча
        reviews = Review.query.filter_by(batch_id=batch_id).all()
        
        if not reviews:
            return {'error': 'Батч не найден или пуст'}
        
        # Анализируем каждый отзыв
        analyzed_count = 0
        for review in reviews:
            self.analyze_review(review)
            analyzed_count += 1
        
        # Сохраняем изменения
        db.session.commit()
        
        # Обновляем время анализа батча
        batch = Batch.query.get(batch_id)
        if batch:
            batch.analyzed_at = datetime.utcnow()
            db.session.commit()
        
        return {
            'batch_id': batch_id,
            'analyzed_count': analyzed_count,
            'success': True
        }
    
    def analyze_all_unanalyzed(self):
        """
        Анализ всех неанализированных отзывов
        
        Returns:
            dict: Статистика анализа
        """
        # Находим отзывы без тональности
        unanalyzed = Review.query.filter(Review.sentiment.is_(None)).all()
        
        analyzed_count = 0
        for review in unanalyzed:
            self.analyze_review(review)
            analyzed_count += 1
        
        if analyzed_count > 0:
            db.session.commit()
        
        return {
            'analyzed_count': analyzed_count,
            'success': True
        }
