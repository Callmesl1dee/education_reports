"""
Модели базы данных
"""
from app import db
from datetime import datetime


class Review(db.Model):
    """Модель отзыва"""
    
    __tablename__ = 'reviews'
    
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.Text, nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    aspect = db.Column(db.String(50), nullable=False)
    sentiment = db.Column(db.String(20))
    criticality = db.Column(db.String(20))
    batch_id = db.Column(db.String(50), db.ForeignKey('batches.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Связь с батчем
    batch = db.relationship('Batch', back_populates='reviews')
    
    def __repr__(self):
        return f'<Review {self.id}: {self.rating}★ - {self.aspect}>'
    
    def to_dict(self):
        """Преобразование в словарь для JSON"""
        return {
            'id': self.id,
            'text': self.text,
            'rating': self.rating,
            'aspect': self.aspect,
            'sentiment': self.sentiment,
            'criticality': self.criticality,
            'batch_id': self.batch_id,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Batch(db.Model):
    """Модель батча отзывов"""
    
    __tablename__ = 'batches'
    
    id = db.Column(db.String(50), primary_key=True)
    review_count = db.Column(db.Integer, nullable=False)
    generated_at = db.Column(db.DateTime, default=datetime.utcnow)
    analyzed_at = db.Column(db.DateTime)
    
    # Связь с отзывами
    reviews = db.relationship('Review', back_populates='batch', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Batch {self.id}: {self.review_count} отзывов>'
    
    def to_dict(self):
        """Преобразование в словарь для JSON"""
        return {
            'id': self.id,
            'review_count': self.review_count,
            'generated_at': self.generated_at.isoformat() if self.generated_at else None,
            'analyzed_at': self.analyzed_at.isoformat() if self.analyzed_at else None
        }


class Report(db.Model):
    """Модель отчета"""
    
    __tablename__ = 'reports'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    batch_ids = db.Column(db.Text)  # JSON array
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Report {self.id}: {self.title}>'
    
    def to_dict(self):
        """Преобразование в словарь для JSON"""
        import json
        batch_list = json.loads(self.batch_ids) if self.batch_ids else []
        batch_id = batch_list[0] if batch_list else None
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'batch_id': batch_id,
            'batch_ids': batch_list,
            'filename': f'report_{self.id}.pdf',
            'file_path': f'/reports/report_{self.id}.pdf',
            'generated_at': self.created_at.isoformat() if self.created_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
