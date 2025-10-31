"""
Генератор отчетов
"""
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import cm
import os

from app import db
from app.models import Report
from app.metrics import MetricsCalculator


class ReportGenerator:
    """Генератор управленческих отчетов"""
    
    def __init__(self):
        self.calculator = MetricsCalculator()
    
    def generate_text_summary(self, batch_id=None):
        """Генерация текстового резюме"""
        metrics = self.calculator.get_all_metrics(batch_id)
        
        title = f"Отчет по батчу {batch_id}" if batch_id else "Общий отчет"
        summary = f"{title}\n"
        summary += f"Дата: {datetime.now().strftime('%d.%m.%Y %H:%M')}\n\n"
        summary += "ОСНОВНЫЕ ПОКАЗАТЕЛИ\n"
        summary += f"Всего отзывов: {metrics['total_reviews']}\n"
        summary += f"Средняя оценка: {metrics['average_rating']}/5.0\n"
        summary += f"CSAT: {metrics['csat']}%\n\n"
        
        sent = metrics['sentiment_distribution']
        summary += "Распределение по тональности:\n"
        summary += f"  Позитивные: {sent['positive']} ({sent['positive_percent']}%)\n"
        summary += f"  Нейтральные: {sent['neutral']} ({sent['neutral_percent']}%)\n"
        summary += f"  Негативные: {sent['negative']} ({sent['negative_percent']}%)\n\n"
        
        if metrics['top_issues']:
            summary += "Топ-проблемы:\n"
            for i, issue in enumerate(metrics['top_issues'], 1):
                summary += f"  {i}. {issue['aspect']}: {issue['count']} отзывов\n"
        
        return summary
    
    def generate_pdf_report(self, batch_id=None):
        """Генерация PDF отчета"""
        reports_dir = os.path.join(os.path.dirname(__file__), '..', 'reports')
        os.makedirs(reports_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'report_{batch_id or "all"}_{timestamp}.pdf'
        filepath = os.path.join(reports_dir, filename)
        
        doc = SimpleDocTemplate(filepath, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()
        
        metrics = self.calculator.get_all_metrics(batch_id)
        
        # Заголовок
        title = f"Отчет по батчу {batch_id}" if batch_id else "Общий отчет"
        story.append(Paragraph(title, styles['Title']))
        story.append(Spacer(1, 0.5*cm))
        
        # Дата
        date_text = f"Дата: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
        story.append(Paragraph(date_text, styles['Normal']))
        story.append(Spacer(1, 1*cm))
        
        # Метрики
        story.append(Paragraph("Основные показатели", styles['Heading1']))
        story.append(Spacer(1, 0.3*cm))
        
        data = [
            ['Показатель', 'Значение'],
            ['Всего отзывов', str(metrics['total_reviews'])],
            ['Средняя оценка', f"{metrics['average_rating']}/5.0"],
            ['CSAT', f"{metrics['csat']}%"]
        ]
        
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(table)
        story.append(Spacer(1, 1*cm))
        
        # Тональность
        story.append(Paragraph("Распределение по тональности", styles['Heading1']))
        story.append(Spacer(1, 0.3*cm))
        
        sent = metrics['sentiment_distribution']
        sent_data = [
            ['Тональность', 'Количество', 'Процент'],
            ['Позитивные', str(sent['positive']), f"{sent['positive_percent']}%"],
            ['Нейтральные', str(sent['neutral']), f"{sent['neutral_percent']}%"],
            ['Негативные', str(sent['negative']), f"{sent['negative_percent']}%"]
        ]
        
        sent_table = Table(sent_data)
        sent_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(sent_table)
        
        doc.build(story)
        
        # Сохранение в БД
        import json
        title = f"Отчет по батчу {batch_id}" if batch_id else "Общий отчет"
        report = Report(
            title=title,
            content=self.generate_text_summary(batch_id),
            batch_ids=json.dumps([batch_id] if batch_id else [])
        )
        db.session.add(report)
        db.session.commit()
        
        return filepath
    
    def get_all_reports(self):
        """Получение списка всех отчетов"""
        return Report.query.order_by(Report.created_at.desc()).all()
