#!/usr/bin/env python
"""
Скрипт для проверки корректности подсчетов и отображения данных
"""
from app import create_app, db
from app.models import Review, Batch
from app.metrics import MetricsCalculator
from app.generator import ReviewGenerator

def verify_metrics():
    """Проверка корректности метрик"""
    app = create_app('development')
    
    with app.app_context():
        print("=" * 60)
        print("ПРОВЕРКА КОРРЕКТНОСТИ ПОДСЧЕТОВ И ОТОБРАЖЕНИЯ")
        print("=" * 60)
        print()
        
        # 1. Проверим общее количество отзывов
        print("1. Проверка общего количества отзывов...")
        total_reviews = Review.query.count()
        calculator = MetricsCalculator()
        calculated_total = calculator.get_total_reviews()
        
        print(f"   Из БД напрямую: {total_reviews}")
        print(f"   Из калькулятора: {calculated_total}")
        assert total_reviews == calculated_total, "❌ Ошибка: несоответствие подсчетов!"
        print("   ✅ Совпадает")
        print()
        
        # 2. Проверим среднюю оценку
        print("2. Проверка средней оценки...")
        reviews = Review.query.all()
        if reviews:
            manual_avg = sum(r.rating for r in reviews) / len(reviews)
            calculated_avg = calculator.get_average_rating()
            
            print(f"   Ручной расчет: {manual_avg:.2f}")
            print(f"   Из калькулятора: {calculated_avg:.2f}")
            assert abs(manual_avg - calculated_avg) < 0.01, "❌ Ошибка: несоответствие средней оценки!"
            print("   ✅ Совпадает")
        else:
            print("   ⚠️ Нет отзывов для проверки")
        print()
        
        # 3. Проверим CSAT
        print("3. Проверка CSAT (оценки 4-5)...")
        if reviews:
            satisfied_count = sum(1 for r in reviews if r.rating >= 4)
            manual_csat = (satisfied_count / len(reviews)) * 100
            calculated_csat = calculator.get_csat()
            
            print(f"   Удовлетворенных: {satisfied_count} из {len(reviews)}")
            print(f"   Ручной расчет: {manual_csat:.1f}%")
            print(f"   Из калькулятора: {calculated_csat:.1f}%")
            assert abs(manual_csat - calculated_csat) < 0.1, "❌ Ошибка: несоответствие CSAT!"
            print("   ✅ Совпадает")
        print()
        
        # 4. Проверим распределение по тональности
        print("4. Проверка распределения по тональности...")
        if reviews:
            manual_sent = {
                'positive': sum(1 for r in reviews if r.sentiment == 'positive'),
                'neutral': sum(1 for r in reviews if r.sentiment == 'neutral'),
                'negative': sum(1 for r in reviews if r.sentiment == 'negative')
            }
            calculated_sent = calculator.get_sentiment_distribution()
            
            print(f"   Ручной подсчет:")
            print(f"     - Позитивные: {manual_sent['positive']}")
            print(f"     - Нейтральные: {manual_sent['neutral']}")
            print(f"     - Негативные: {manual_sent['negative']}")
            
            print(f"   Из калькулятора:")
            print(f"     - Позитивные: {calculated_sent['positive']}")
            print(f"     - Нейтральные: {calculated_sent['neutral']}")
            print(f"     - Негативные: {calculated_sent['negative']}")
            
            assert manual_sent['positive'] == calculated_sent['positive'], "❌ Ошибка: позитивные!"
            assert manual_sent['neutral'] == calculated_sent['neutral'], "❌ Ошибка: нейтральные!"
            assert manual_sent['negative'] == calculated_sent['negative'], "❌ Ошибка: негативные!"
            print("   ✅ Совпадает")
        print()
        
        # 5. Проверим распределение по оценкам
        print("5. Проверка распределения по оценкам...")
        if reviews:
            manual_ratings = {i: sum(1 for r in reviews if r.rating == i) for i in range(1, 6)}
            calculated_ratings = calculator.get_rating_distribution()
            
            print(f"   Ручной подсчет:")
            for rating in range(1, 6):
                print(f"     - {rating}★: {manual_ratings[rating]}")
            
            print(f"   Из калькулятора:")
            for rating in range(1, 6):
                print(f"     - {rating}★: {calculated_ratings.get(rating, 0)}")
            
            for rating in range(1, 6):
                assert manual_ratings[rating] == calculated_ratings.get(rating, 0), f"❌ Ошибка: оценка {rating}!"
            print("   ✅ Совпадает")
        print()
        
        # 6. Проверим распределение по темам
        print("6. Проверка распределения по темам...")
        if reviews:
            manual_aspects = {}
            for r in reviews:
                manual_aspects[r.aspect] = manual_aspects.get(r.aspect, 0) + 1
            
            calculated_aspects = calculator.get_aspect_distribution()
            
            print(f"   Ручной подсчет:")
            for aspect, count in sorted(manual_aspects.items()):
                print(f"     - {aspect}: {count}")
            
            print(f"   Из калькулятора:")
            for aspect, count in sorted(calculated_aspects.items()):
                print(f"     - {aspect}: {count}")
            
            for aspect in manual_aspects:
                assert manual_aspects[aspect] == calculated_aspects.get(aspect, 0), f"❌ Ошибка: аспект {aspect}!"
            print("   ✅ Совпадает")
        print()
        
        # 7. Проверим топ-проблемы
        print("7. Проверка топ-проблем (негативные отзывы)...")
        if reviews:
            negative_by_aspect = {}
            for r in reviews:
                if r.sentiment == 'negative':
                    negative_by_aspect[r.aspect] = negative_by_aspect.get(r.aspect, 0) + 1
            
            manual_top = sorted(negative_by_aspect.items(), key=lambda x: x[1], reverse=True)[:5]
            calculated_top = calculator.get_top_issues()
            
            print(f"   Ручной подсчет топ-проблем:")
            for aspect, count in manual_top:
                print(f"     - {aspect}: {count} негативных отзывов")
            
            print(f"   Из калькулятора:")
            for issue in calculated_top:
                print(f"     - {issue['aspect']}: {issue['count']} негативных отзывов")
            
            if calculated_top:
                for i, (aspect, count) in enumerate(manual_top):
                    if i < len(calculated_top):
                        assert calculated_top[i]['aspect'] == aspect, "❌ Ошибка: порядок аспектов!"
                        assert calculated_top[i]['count'] == count, "❌ Ошибка: количество проблем!"
            print("   ✅ Совпадает")
        print()
        
        # 8. Итоговая проверка API
        print("8. Проверка полного API ответа...")
        all_metrics = calculator.get_all_metrics()
        
        required_keys = [
            'total_reviews', 'average_rating', 'csat',
            'sentiment_distribution', 'aspect_distribution',
            'rating_distribution', 'top_issues', 'criticality_distribution'
        ]
        
        for key in required_keys:
            assert key in all_metrics, f"❌ Ошибка: отсутствует ключ {key}!"
        print("   ✅ Все ключи присутствуют")
        print()
        
        print("=" * 60)
        print("✅ ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ УСПЕШНО!")
        print("=" * 60)
        print()
        print("ИТОГ:")
        print(f"- Всего отзывов: {total_reviews}")
        print(f"- Средняя оценка: {calculated_avg:.2f}/5.0" if reviews else "- Нет данных")
        print(f"- CSAT: {calculated_csat:.1f}%" if reviews else "- Нет данных")
        print()

if __name__ == '__main__':
    verify_metrics()
