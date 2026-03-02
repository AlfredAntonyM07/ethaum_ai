"""
EthAum.ai - AI-Powered SaaS Marketplace
Extended with Review System, Enterprise Matchmaking, and Quadrant Dashboard
"""
from flask import Flask, render_template, request, redirect, url_for, jsonify, Response
from models import db, Startup, Review, Enterprise
from utils import (
    calculate_credibility_score, 
    assign_quadrant, 
    update_startup_metrics,
    match_enterprise_to_startups,
    calculate_sentiment_score
)

# -----------------------------
# App Configuration
# -----------------------------

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database with app
db.init_app(app)

# -----------------------------
# EXISTING ROUTES (Preserved)
# -----------------------------

@app.route("/")
def index():
    """Homepage showing all startups"""
    startups = Startup.query.order_by(Startup.upvotes.desc()).all()
    return render_template("index.html", startups=startups)


@app.route("/launch", methods=["GET", "POST"])
def launch():
    """Launch a new startup"""
    if request.method == "POST":
        name = request.form["name"]
        tagline = request.form["tagline"]
        description = request.form["description"]
        arr_range = request.form["arr_range"]
        industry = request.form["industry"]

        new_startup = Startup(
            name=name,
            tagline=tagline,
            description=description,
            arr_range=arr_range,
            industry=industry
        )

        db.session.add(new_startup)
        db.session.commit()

        return redirect(url_for("index"))

    return render_template("launch.html")


@app.route("/upvote/<int:id>")
def upvote(id):
    """
    Upvote a startup
    NOW: Also recalculates credibility score and quadrant
    """
    startup = Startup.query.get_or_404(id)
    startup.upvotes += 1
    
    # NEW: Update metrics after upvote
    update_startup_metrics(startup, db)
    
    return redirect(request.referrer or url_for("index"))


# -----------------------------
# NEW ROUTES: Review System
# -----------------------------

@app.route("/startup/<int:id>")
def startup_detail(id):
    """
    Startup detail page with reviews (G2-style)
    Shows startup info + all reviews + review form
    """
    startup = Startup.query.get_or_404(id)
    reviews = Review.query.filter_by(startup_id=id).all()
    avg_rating = startup.get_average_rating()
    
    return render_template(
        "startup_profile.html", 
        startup=startup, 
        reviews=reviews,
        avg_rating=avg_rating
    )


@app.route("/startup/<int:id>/review", methods=["POST"])
def submit_review(id):
    """
    Submit a review for a startup
    Automatically recalculates credibility score
    """
    startup = Startup.query.get_or_404(id)
    
    review_text = request.form["review_text"]
    rating = int(request.form["rating"])
    reviewer_name = request.form.get("reviewer_name", "Anonymous")
    
    # Calculate sentiment score
    sentiment = calculate_sentiment_score(review_text)
    
    # Create new review
    new_review = Review(
        startup_id=id,
        review_text=review_text,
        rating=rating,
        sentiment_score=sentiment,
        reviewer_name=reviewer_name,
        verified=False  # Can be set to True with verification logic
    )
    
    db.session.add(new_review)
    db.session.commit()
    
    # Recalculate startup metrics
    update_startup_metrics(startup, db)
    
    return redirect(url_for("startup_detail", id=id))


# -----------------------------
# NEW ROUTES: Enterprise Matchmaking
# -----------------------------

@app.route("/enterprise/register", methods=["GET", "POST"])
def enterprise_register():
    """Register a new enterprise client"""
    if request.method == "POST":
        company_name = request.form["company_name"]
        industry = request.form["industry"]
        budget = request.form["budget"]
        integration_needs = request.form["integration_needs"]
        description = request.form["description"]
        
        new_enterprise = Enterprise(
            company_name=company_name,
            industry=industry,
            budget=budget,
            integration_needs=integration_needs,
            description=description
        )
        
        db.session.add(new_enterprise)
        db.session.commit()
        
        return redirect(url_for("enterprise_match", id=new_enterprise.id))
    
    return render_template("enterprise_register.html")


@app.route("/enterprise/<int:id>/match")
def enterprise_match(id):
    """
    AI-powered matchmaking for enterprise
    Uses TF-IDF + Cosine Similarity to find best startup matches
    """
    enterprise = Enterprise.query.get_or_404(id)
    all_startups = Startup.query.all()
    
    # Get AI-powered matches
    matches = match_enterprise_to_startups(enterprise, all_startups)
    
    return render_template(
        "enterprise_dashboard.html",
        enterprise=enterprise,
        matches=matches
    )


# -----------------------------
# NEW ROUTES: Quadrant Dashboard
# -----------------------------

@app.route("/dashboard")
def dashboard():
    """
    Quadrant dashboard showing startups grouped by category:
    - Leader: High credibility + High upvotes
    - Challenger: High upvotes, lower credibility
    - Innovator: High credibility, fewer upvotes
    - Niche Player: Lower metrics
    """
    leaders = Startup.query.filter_by(quadrant="Leader").all()
    challengers = Startup.query.filter_by(quadrant="Challenger").all()
    innovators = Startup.query.filter_by(quadrant="Innovator").all()
    niche_players = Startup.query.filter_by(quadrant="Niche Player").all()
    
    return render_template(
        "dashboard.html",
        leaders=leaders,
        challengers=challengers,
        innovators=innovators,
        niche_players=niche_players
    )


# -----------------------------
# NEW ROUTES: Embeddable Badge System
# -----------------------------

@app.route("/badge/<int:startup_id>.js")
def badge_js(startup_id):
    """
    Returns JavaScript code that can be embedded on external websites
    
    HOW IT WORKS:
    - Flask returns JavaScript (not HTML)
    - JavaScript creates a badge dynamically
    - External sites include: <script src="https://ethaum.ai/badge/123.js"></script>
    
    The badge shows:
    - Startup name
    - Credibility score
    - Quadrant
    """
    startup = Startup.query.get_or_404(startup_id)
    
    # Generate JavaScript code
    js_code = f"""
(function() {{
    var badge = document.createElement('div');
    badge.id = 'ethaum-badge-{startup_id}';
    badge.style.cssText = 'border: 2px solid #4CAF50; padding: 15px; border-radius: 8px; background: #f9f9f9; font-family: Arial; max-width: 300px;';
    
    badge.innerHTML = `
        <h3 style="margin: 0 0 10px 0; color: #333;">🚀 {startup.name}</h3>
        <p style="margin: 5px 0;"><strong>Credibility Score:</strong> {startup.credibility_score:.1f}/100</p>
        <p style="margin: 5px 0;"><strong>Quadrant:</strong> {startup.quadrant}</p>
        <p style="margin: 5px 0;"><strong>Upvotes:</strong> {startup.upvotes}</p>
        <a href="http://localhost:5000/startup/{startup_id}" style="color: #4CAF50; text-decoration: none;">View on EthAum.ai →</a>
    `;
    
    document.currentScript.parentNode.insertBefore(badge, document.currentScript);
}})();
"""
    
    # Return as JavaScript content type
    return Response(js_code, mimetype='application/javascript')


# -----------------------------
# Run Server
# -----------------------------

if __name__ == "__main__":
    print("🚀 Starting EthAum AI...")
    with app.app_context():
        db.create_all()
        print("✅ Database initialized")
    app.run(debug=True)
