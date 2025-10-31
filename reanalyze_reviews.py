#!/usr/bin/env python
"""
Скрипт для переанализа существующих отзывов с новым алгоритмом
"""
from app import create_app, db
from app.models import Review
from app.analyzer import ReviewAnalyzer

def reanalyze_all_reviews():
    """Переанализ всех отзывов"""
    app = create_app('development')
    
    with app.app_context():
        print("=" * 60)
        print("ПЕРЕАНАЛИЗ ОТЗЫВОВ С НОВЫМ АЛГОРИТМОМ")
        print("=" * 60)
        print()
        
        # Получаем все отзывы
        reviews = Review.query.all()
        total = len(reviews)
        
        if total == 0:
            print("⚠️ Отзывов не найдено")
            return
        
        print(f"Найдено отзывов: {total}")
        print("Начинаю переанализ...")
        print()
        
        analyzer = ReviewAnalyzer()
        
        # Подсчет изменений
        changed_count = 0
        sentiment_changes = {
            'neutral->positive': 0,
            'neutral->negative': 0,
            'positive->neutral': 0,
            'negative->neutral': 0,
            'positive->negative': 0,
            'negative->positive': 0
        }
        
        # Переанализируем каждый отзыв
        for i, review in enumerate(reviews, 1):
            old_sentiment = review.sentiment
            
            # Новый анализ
            new_sentiment = analyzer.analyze_sentiment(review.text, review.rating)
            
            if old_sentiment != new_sentiment:
                changed_count += 1
                change_key = f'{old_sentiment}->{new_sentiment}'
                if change_key in sentiment_changes:
                    sentiment_changes[change_key] += 1
                
                # Обновляем отзыв
                review.sentiment = new_sentiment
                review.criticality = analyzer.assess_criticality(review.text, new_sentiment)
            
            # Прогресс каждые 100 отзывов
            if i % 100 == 0:
                print(f"  Обработано: {i}/{total}")
        
        # Сохраняем изменения
        db.session.commit()
        
        print()
        print("=" * 60)
        print("✅ ПЕРЕАНАЛИЗ ЗАВЕРШЕН")
        print("=" * 60)
        print()
        print(f"Всего отзывов: {total}")
        print(f"Изменено: {changed_count} ({changed_count/total*100:.1f}%)")
        print()
        
        print("Детализация изменений:")
        for change, count in sentiment_changes.items():
            if count > 0:
                print(f"  {change}: {count}")
        print()
        
        # Новое распределение
        positive = Review.query.filter_by(sentiment='positive').count()
        neutral = Review.query.filter_by(sentiment='neutral').count()
        negative = Review.query.filter_by(sentiment='negative').count()
        
        print("Новое распределение по тональности:")
        print(f"  Позитивные: {positive} ({positive/total*100:.1f}%)")
        print(f"  Нейтральные: {neutral} ({neutral/total*100:.1f}%)")
        print(f"  Негативные: {negative} ({negative/total*100:.1f}%)")
        print()

if __name__ == '__main__':
    reanalyze_all_reviews()
