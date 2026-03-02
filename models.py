"""
Database Models for EthAum.ai
All models are defined here for clean separation
"""
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# -----------------------------
# Startup Model (Extended)
# -----------------------------

class Startup(db.Model):
    """Represents a startup on the platform"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    tagline = db.Column(db.String(300))
    description = db.Column(db.Text)
    arr_range = db.Column(db.String(100))
    industry = db.Column(db.String(200))
    upvotes = db.Column(db.Integer, default=0)
    credibility_score = db.Column(db.Float, default=0)
    quadrant = db.Column(db.String(100), default="Niche Player")
    
    # Relationship to reviews
    reviews = db.relationship('Review', backref='startup', lazy=True, cascade='all, delete-orphan')
    
    def get_average_rating(self):
        """Calculate average rating from all reviews"""
        if not self.reviews:
            return 0
        total = sum(review.rating for review in self.reviews)
        return round(total / len(self.reviews), 2)


# -----------------------------
# Review Model (NEW - G2-style)
# -----------------------------

class Review(db.Model):
    """G2-style reviews for startups"""
    id = db.Column(db.Integer, primary_key=True)
    startup_id = db.Column(db.Integer, db.ForeignKey('startup.id'), nullable=False)
    review_text = db.Column(db.Text, nullable=False)
    rating = db.Column(db.Integer, nullable=False)  # 1-5 stars
    sentiment_score = db.Column(db.Float, default=0)  # -1 to 1
    verified = db.Column(db.Boolean, default=False)
    reviewer_name = db.Column(db.String(200))
    
    def __repr__(self):
        return f'<Review {self.id} for Startup {self.startup_id}>'


# -----------------------------
# Enterprise Model (NEW - For Matchmaking)
# -----------------------------

class Enterprise(db.Model):
    """Enterprise clients looking for startup solutions"""
    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(200), nullable=False)
    industry = db.Column(db.String(200))
    budget = db.Column(db.String(100))
    integration_needs = db.Column(db.Text)  # What they're looking for
    description = db.Column(db.Text)
    
    def __repr__(self):
        return f'<Enterprise {self.company_name}>'
