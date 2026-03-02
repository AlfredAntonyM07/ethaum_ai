# EthAum.ai - AI-Powered SaaS Marketplace

A complete Flask-based SaaS marketplace with AI-powered matchmaking, review system, and quadrant dashboard.

## 🚀 Features

### 1. Review System (G2-style)
- Users can leave reviews with 1-5 star ratings
- Automatic sentiment analysis
- Reviews impact credibility scores
- Verified review badges

### 2. Enterprise Matchmaking Engine
- AI-powered startup recommendations
- Uses TF-IDF + Cosine Similarity
- Matches enterprises with relevant startups
- Top 5 ranked results with similarity scores

### 3. Quadrant Dashboard
- **Leaders**: High credibility (>70) + High upvotes (>20)
- **Challengers**: High upvotes (>20), building credibility
- **Innovators**: High credibility (>70), growing traction
- **Niche Players**: Building both metrics

### 4. Embeddable Badge System
- JavaScript badges for external websites
- Shows startup name, score, and quadrant
- Easy integration with one line of code

### 5. Credibility Scoring
**Formula**: `Score = min((upvotes × 5) + (avg_rating × 10), 100)`

Automatically recalculates when:
- Startup receives upvote
- New review is submitted

## 📁 Project Structure

```
ethaum-ai/
├── app.py                 # Main Flask application
├── models.py              # Database models (Startup, Review, Enterprise)
├── utils.py               # Scoring & AI matching logic
├── templates/
│   ├── base.html          # Base template with navbar
│   ├── index.html         # Homepage with startup cards
│   ├── launch.html        # Launch new startup form
│   ├── dashboard.html     # Quadrant dashboard
│   ├── startup_profile.html    # Startup detail + reviews
│   ├── enterprise_register.html # Enterprise registration
│   └── enterprise_dashboard.html # AI match results
├── static/
│   └── style.css          # Custom Bootstrap styles
├── database.db            # SQLite database
└── requirements.txt       # Python dependencies
```

## 🛠️ Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python app.py
```

3. Open browser to: `http://localhost:5000`

## 🔧 What Changed from Original

### Extended (Not Rebuilt):
- ✅ Kept all existing routes working
- ✅ Preserved database structure
- ✅ Added new models without breaking old ones
- ✅ Refactored code into models.py and utils.py

### New Features Added:
1. Review model with sentiment analysis
2. Enterprise model for matchmaking
3. AI matching algorithm (TF-IDF + Cosine Similarity)
4. Quadrant classification system
5. Embeddable JavaScript badges
6. Bootstrap UI with responsive design
7. Navigation bar across all pages

### Updated Scoring:
- Old: Basic upvote counting
- New: `(upvotes × 5) + (avg_rating × 10)` capped at 100

## 🎯 How to Use

### For Startups:
1. Go to `/launch` to submit your startup
2. Get upvotes and reviews to increase credibility
3. Embed your badge on your website

### For Enterprises:
1. Go to `/enterprise/register`
2. Describe your needs and integration requirements
3. Get AI-powered startup recommendations

### View Dashboard:
- Visit `/dashboard` to see all startups by quadrant

## 🤖 AI Matching Explained

**TF-IDF (Term Frequency-Inverse Document Frequency)**:
- Converts text into numerical vectors
- Highlights unique, important words
- Reduces weight of common words

**Cosine Similarity**:
- Measures angle between vectors
- Range: 0 (different) to 1 (identical)
- Used by Netflix, Spotify, LinkedIn

## 📊 Database Schema

### Startup
- id, name, tagline, description
- arr_range, industry
- upvotes, credibility_score, quadrant
- reviews (relationship)

### Review
- id, startup_id (FK)
- review_text, rating (1-5)
- sentiment_score, verified
- reviewer_name

### Enterprise
- id, company_name, industry
- budget, integration_needs
- description

## 🎨 UI Features

- Bootstrap 5 responsive design
- Card-based layout
- Color-coded quadrants
- Sticky review form
- Mobile-friendly navigation

## 🔗 Routes

- `/` - Homepage
- `/launch` - Launch startup
- `/startup/<id>` - Startup profile + reviews
- `/upvote/<id>` - Upvote startup
- `/dashboard` - Quadrant dashboard
- `/enterprise/register` - Enterprise registration
- `/enterprise/<id>/match` - AI matches
- `/badge/<id>.js` - Embeddable badge

## 📝 Notes

- All existing functionality preserved
- Code is beginner-friendly with comments
- Database migrations handled automatically
- No breaking changes to original structure
