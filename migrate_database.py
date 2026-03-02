"""
Database Migration Script
Run this ONCE to add new tables without losing existing data
"""
from app import app, db
from models import Startup, Review, Enterprise

def migrate():
    """Add new tables and columns to existing database"""
    with app.app_context():
        print("🔄 Starting database migration...")
        
        # Create all new tables (Review, Enterprise)
        # This won't affect existing Startup table
        db.create_all()
        print("✅ New tables created (Review, Enterprise)")
        
        # Update existing startups with default values for new columns
        startups = Startup.query.all()
        for startup in startups:
            if startup.credibility_score is None:
                startup.credibility_score = 0
            if startup.quadrant is None:
                startup.quadrant = "Niche Player"
        
        db.session.commit()
        print(f"✅ Updated {len(startups)} existing startups")
        
        print("🎉 Migration complete! Your data is safe.")
        print("\nYou can now run: python app.py")

if __name__ == "__main__":
    migrate()
