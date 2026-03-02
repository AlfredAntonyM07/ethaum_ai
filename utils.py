"""
Utility Functions for EthAum.ai
Contains scoring logic and AI matchmaking engine
"""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np


# -----------------------------
# Credibility Scoring
# -----------------------------

def calculate_credibility_score(startup):
    """
    Calculate credibility score based on upvotes and reviews
    
    Formula: Score = min((upvotes * 5) + (avg_rating * 10), 100)
    
    This ensures:
    - Each upvote contributes 5 points
    - Each star rating contributes 10 points
    - Maximum score is capped at 100
    """
    avg_rating = startup.get_average_rating()
    score = (startup.upvotes * 5) + (avg_rating * 10)
    return min(score, 100)


def assign_quadrant(credibility_score, upvotes):
    """
    Assign startup to a quadrant based on credibility and popularity
    
    Quadrants:
    - Leader: High credibility (>70) + High upvotes (>20)
    - Challenger: High upvotes (>20) but lower credibility
    - Innovator: High credibility (>70) but fewer upvotes
    - Niche Player: Lower credibility and upvotes
    """
    if credibility_score > 70 and upvotes > 20:
        return "Leader"
    elif upvotes > 20:
        return "Challenger"
    elif credibility_score > 70:
        return "Innovator"
    else:
        return "Niche Player"


def update_startup_metrics(startup, db):
    """
    Recalculate and update startup's credibility score and quadrant
    Called after upvotes or new reviews
    """
    startup.credibility_score = calculate_credibility_score(startup)
    startup.quadrant = assign_quadrant(startup.credibility_score, startup.upvotes)
    db.session.commit()


# -----------------------------
# AI Matchmaking Engine
# -----------------------------

def match_enterprise_to_startups(enterprise, startups):
    """
    AI-powered matchmaking using TF-IDF and Cosine Similarity
    
    HOW IT WORKS:
    
    1. TF-IDF (Term Frequency-Inverse Document Frequency):
       - Converts text into numerical vectors
       - Gives higher weight to unique, important words
       - Reduces weight of common words like "the", "and"
       
    2. Cosine Similarity:
       - Measures angle between two vectors
       - Range: 0 (completely different) to 1 (identical)
       - Ignores document length, focuses on content similarity
    
    Example:
    Enterprise needs: "cloud storage API integration"
    Startup A: "cloud-based storage solutions with REST API"
    Startup B: "mobile gaming platform"
    
    Result: Startup A will have higher similarity score
    
    Args:
        enterprise: Enterprise object with description and integration_needs
        startups: List of Startup objects
    
    Returns:
        List of tuples: [(startup, similarity_score), ...]
        Sorted by similarity score (highest first)
    """
    
    # Combine enterprise requirements into one text
    enterprise_text = f"{enterprise.description} {enterprise.integration_needs} {enterprise.industry}"
    
    # Prepare startup texts
    startup_texts = []
    for startup in startups:
        startup_text = f"{startup.description} {startup.industry} {startup.tagline}"
        startup_texts.append(startup_text)
    
    # Edge case: no startups
    if not startup_texts:
        return []
    
    # Create TF-IDF vectors
    # This converts all texts into numerical vectors
    vectorizer = TfidfVectorizer(stop_words='english')
    
    # Fit on all documents (enterprise + startups)
    all_texts = [enterprise_text] + startup_texts
    tfidf_matrix = vectorizer.fit_transform(all_texts)
    
    # First row is enterprise, rest are startups
    enterprise_vector = tfidf_matrix[0:1]
    startup_vectors = tfidf_matrix[1:]
    
    # Calculate cosine similarity between enterprise and each startup
    similarities = cosine_similarity(enterprise_vector, startup_vectors)[0]
    
    # Pair startups with their similarity scores
    matches = list(zip(startups, similarities))
    
    # Sort by similarity score (highest first)
    matches.sort(key=lambda x: x[1], reverse=True)
    
    # Return top 5 matches
    return matches[:5]


# -----------------------------
# Sentiment Analysis (Simple)
# -----------------------------

def calculate_sentiment_score(review_text):
    """
    Simple sentiment analysis based on positive/negative keywords
    
    Returns:
        Float between -1 (very negative) and 1 (very positive)
    
    Note: For production, consider using libraries like:
    - TextBlob
    - VADER
    - Transformers (BERT-based models)
    """
    positive_words = ['great', 'excellent', 'amazing', 'love', 'best', 'awesome', 
                      'fantastic', 'wonderful', 'good', 'helpful', 'innovative']
    negative_words = ['bad', 'terrible', 'worst', 'hate', 'poor', 'awful', 
                      'disappointing', 'useless', 'broken', 'slow']
    
    text_lower = review_text.lower()
    
    positive_count = sum(1 for word in positive_words if word in text_lower)
    negative_count = sum(1 for word in negative_words if word in text_lower)
    
    total = positive_count + negative_count
    if total == 0:
        return 0
    
    # Calculate score between -1 and 1
    score = (positive_count - negative_count) / total
    return round(score, 2)
