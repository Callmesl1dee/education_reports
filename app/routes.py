"""
Маршруты приложения
"""
from flask import Blueprint, render_template, jsonify, request

# Blueprints
main_bp = Blueprint('main', __name__)
api_bp = Blueprint('api', __name__, url_prefix='/api')


# ============ Основные страницы ============

@main_bp.route('/')
def index():
    """Главная страница (Dashboard)"""
    return render_template('dashboard.html')


@main_bp.route('/reviews')
def reviews_page():
    """Страница списка отзывов"""
    return render_template('reviews.html')


@main_bp.route('/analytics')
def analytics_page():
    """Страница аналитики"""
    return render_template('analytics.html')


@main_bp.route('/reports')
def reports_page():
    """Страница отчетов"""
    return render_template('report.html')


# ============ API эндпоинты ============

@api_bp.route('/health')
def health():
    """Проверка работоспособности API"""
    return jsonify({'status': 'ok', 'message': 'API работает'})


@api_bp.route('/generate', methods=['POST'])
def generate_reviews():
    """Генерация отзывов"""
    from app.generator import ReviewGenerator
    from flask import current_app
    
    try:
        # Получение параметров
        data = request.get_json() or {}
        count = data.get('count', current_app.config['DEFAULT_REVIEWS_COUNT'])
        
        # Валидация
        min_count = current_app.config['MIN_REVIEWS_PER_BATCH']
        max_count = current_app.config['MAX_REVIEWS_PER_BATCH']
        
        if count < min_count or count > max_count:
            return jsonify({
                'error': f'Количество отзывов должно быть от {min_count} до {max_count}'
            }), 400
        
        # Генерация
        generator = ReviewGenerator()
        batch = generator.generate_batch(count=count)
        
        return jsonify({
            'success': True,
            'message': f'Сгенерировано {count} отзывов',
            'batch_id': batch.id,
            'count': count
        }), 201
        
    except Exception as e:
        current_app.logger.error(f'Ошибка генерации отзывов: {str(e)}')
        return jsonify({'error': 'Ошибка при генерации отзывов'}), 500


@api_bp.route('/reviews')
def get_reviews():
    """Получение списка отзывов с фильтрацией и пагинацией"""
    from app.models import Review
    
    try:
        # Параметры пагинации
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        # Параметры фильтрации
        batch_id = request.args.get('batch_id')
        sentiment = request.args.get('sentiment')
        aspect = request.args.get('aspect')
        rating = request.args.get('rating', type=int)
        
        # Базовый запрос
        query = Review.query
        
        # Применение фильтров
        if batch_id:
            query = query.filter_by(batch_id=batch_id)
        if sentiment:
            query = query.filter_by(sentiment=sentiment)
        if aspect:
            query = query.filter_by(aspect=aspect)
        if rating:
            query = query.filter_by(rating=rating)
        
        # Сортировка по дате (новые первыми)
        query = query.order_by(Review.created_at.desc())
        
        # Пагинация
        paginated = query.paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'reviews': [review.to_dict() for review in paginated.items],
            'total': paginated.total,
            'page': page,
            'per_page': per_page,
            'pages': paginated.pages
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/metrics')
def get_metrics():
    """Получение метрик"""
    from app.metrics import MetricsCalculator
    
    try:
        batch_id = request.args.get('batch_id')
        
        calculator = MetricsCalculator()
        metrics = calculator.get_all_metrics(batch_id)
        
        return jsonify(metrics)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/batches')
def get_batches():
    """Получение списка батчей"""
    from app.models import Batch
    
    try:
        batches = Batch.query.order_by(Batch.generated_at.desc()).all()
        return jsonify({
            'batches': [batch.to_dict() for batch in batches]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/reports/generate', methods=['POST'])
def generate_report():
    """Генерация отчета"""
    from app.reports import ReportGenerator
    
    try:
        data = request.get_json() or {}
        batch_id = data.get('batch_id')
        
        generator = ReportGenerator()
        filepath = generator.generate_pdf_report(batch_id)
        
        return jsonify({
            'success': True,
            'message': 'Отчет успешно сгенерирован',
            'filepath': filepath
        }), 201
        
    except Exception as e:
        current_app.logger.error(f'Ошибка генерации отчета: {str(e)}')
        return jsonify({'error': 'Ошибка при генерации отчета'}), 500


@api_bp.route('/reports')
def get_reports():
    """Получение списка отчетов"""
    from app.reports import ReportGenerator
    
    try:
        generator = ReportGenerator()
        reports = generator.get_all_reports()
        
        return jsonify({
            'reports': [report.to_dict() for report in reports]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============ Обработка ошибок ============

@main_bp.errorhandler(404)
def not_found(error):
    """Обработка 404 ошибки"""
    return render_template('404.html'), 404


@main_bp.errorhandler(500)
def internal_error(error):
    """Обработка 500 ошибки"""
    return render_template('500.html'), 500
