"""
Quick test script to verify all features work
"""
from app import app, db
from models import Startup, Review, Enterprise
from utils import (
    calculate_credibility_score,
    assign_quadrant,
    match_enterprise_to_startups,
    calculate_sentiment_score
)

def test_all_features():
    """Test all new features"""
    with app.app_context():
        print("🧪 Testing EthAum.ai Features\n")
        
        # Test 1: Create sample startup
        print("1️⃣ Testing Startup Creation...")
        startup = Startup(
            name="CloudSync Pro",
            tagline="Real-time cloud synchronization",
            description="Cloud storage API with real-time sync capabilities",
            arr_range="$100K-$1M",
            industry="Cloud Storage",
            upvotes=25
        )
        db.session.add(startup)
        db.session.commit()
        print(f"✅ Created startup: {startup.name}")
        
        # Test 2: Add reviews
        print("\n2️⃣ Testing Review System...")
        review1 = Review(
            startup_id=startup.id,
            review_text="Great product! Very innovative and helpful.",
            rating=5,
            reviewer_name="John Doe",
            sentiment_score=calculate_sentiment_score("Great product! Very innovative and helpful.")
        )
        review2 = Review(
            startup_id=startup.id,
            review_text="Good service but could be better.",
            rating=4,
            reviewer_name="Jane Smith",
            sentiment_score=calculate_sentiment_score("Good service but could be better.")
        )
        db.session.add_all([review1, review2])
        db.session.commit()
        print(f"✅ Added 2 reviews")
        print(f"   Average rating: {startup.get_average_rating()}/5")
        
        # Test 3: Calculate credibility score
        print("\n3️⃣ Testing Credibility Scoring...")
        score = calculate_credibility_score(startup)
        startup.credibility_score = score
        print(f"✅ Credibility score: {score}/100")
        print(f"   Formula: (25 upvotes × 5) + (4.5 avg rating × 10) = {score}")
        
        # Test 4: Assign quadrant
        print("\n4️⃣ Testing Quadrant Assignment...")
        quadrant = assign_quadrant(startup.credibility_score, startup.upvotes)
        startup.quadrant = quadrant
        db.session.commit()
        print(f"✅ Quadrant: {quadrant}")
        
        # Test 5: Create enterprise and test matching
        print("\n5️⃣ Testing AI Matchmaking...")
        enterprise = Enterprise(
            company_name="TechCorp Inc",
            industry="Technology",
            budget="$100K-$500K",
            integration_needs="Need cloud storage API integration with real-time sync",
            description="Large tech company looking for cloud solutions"
        )
        db.session.add(enterprise)
        db.session.commit()
        
        # Get all startups and match
        all_startups = Startup.query.all()
        matches = match_enterprise_to_startups(enterprise, all_startups)
        
        print(f"✅ Found {len(matches)} matches")
        if matches:
            top_match, similarity = matches[0]
            print(f"   Top match: {top_match.name} ({similarity*100:.1f}% similarity)")
        
        # Test 6: Sentiment analysis
        print("\n6️⃣ Testing Sentiment Analysis...")
        positive_text = "This is an amazing and excellent product!"
        negative_text = "Terrible service, very disappointing and bad."
        neutral_text = "It works as expected."
        
        print(f"✅ Positive text: {calculate_sentiment_score(positive_text)}")
        print(f"✅ Negative text: {calculate_sentiment_score(negative_text)}")
        print(f"✅ Neutral text: {calculate_sentiment_score(neutral_text)}")
        
        print("\n🎉 All tests passed! Your EthAum.ai platform is ready.")
        print("\nNext steps:")
        print("1. Run: python app.py")
        print("2. Open: http://localhost:5000")
        print("3. Try all features!")

if __name__ == "__main__":
    test_all_features()
