"""
Dashboard routes for Mess Food Feedback System.
Real-time rating dashboard with analytics and charts.
Developed by: Member 4
"""
from flask import Blueprint, render_template, jsonify
from flask_login import login_required
from sqlalchemy import func
from models import db, Feedback, MenuItem, User

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
@login_required
def dashboard_home():
    """Main dashboard with real-time stats and charts."""
    # Overall statistics
    total_users = User.query.count()
    total_feedbacks = Feedback.query.count()
    total_menu_items = MenuItem.query.filter_by(is_active=True).count()

    # Average overall rating
    avg_rating_result = db.session.query(func.avg(Feedback.rating)).scalar()
    avg_rating = round(avg_rating_result, 1) if avg_rating_result else 0.0

    # Ratings distribution (1-5 stars)
    rating_distribution = []
    for star in range(1, 6):
        count = Feedback.query.filter_by(rating=star).count()
        rating_distribution.append({'star': star, 'count': count})

    # Average rating per meal type
    meal_type_ratings = db.session.query(
        MenuItem.meal_type,
        func.avg(Feedback.rating).label('avg_rating'),
        func.count(Feedback.id).label('total')
    ).join(Feedback, MenuItem.id == Feedback.menu_item_id) \
     .group_by(MenuItem.meal_type).all()

    meal_ratings = [
        {'meal': r.meal_type, 'avg': round(r.avg_rating, 1), 'total': r.total}
        for r in meal_type_ratings
    ]

    # Top rated items
    top_items = db.session.query(
        MenuItem.name,
        func.avg(Feedback.rating).label('avg_rating'),
        func.count(Feedback.id).label('review_count')
    ).join(Feedback, MenuItem.id == Feedback.menu_item_id) \
     .group_by(MenuItem.id, MenuItem.name) \
     .having(func.count(Feedback.id) >= 1) \
     .order_by(func.avg(Feedback.rating).desc()) \
     .limit(5).all()

    # Lowest rated items (for alerts)
    low_items = db.session.query(
        MenuItem.name,
        func.avg(Feedback.rating).label('avg_rating'),
        func.count(Feedback.id).label('review_count')
    ).join(Feedback, MenuItem.id == Feedback.menu_item_id) \
     .group_by(MenuItem.id, MenuItem.name) \
     .having(func.count(Feedback.id) >= 1) \
     .order_by(func.avg(Feedback.rating)) \
     .limit(5).all()

    # Average rating by day of week
    day_ratings = db.session.query(
        MenuItem.day_of_week,
        func.avg(Feedback.rating).label('avg_rating'),
        func.count(Feedback.id).label('total')
    ).join(Feedback, MenuItem.id == Feedback.menu_item_id) \
     .group_by(MenuItem.day_of_week).all()

    day_data = {r.day_of_week: {'avg': round(r.avg_rating, 1), 'total': r.total} for r in day_ratings}

    # Recent feedbacks
    recent_feedbacks = Feedback.query.order_by(Feedback.created_at.desc()).limit(5).all()

    return render_template('dashboard.html',
                           total_users=total_users,
                           total_feedbacks=total_feedbacks,
                           total_menu_items=total_menu_items,
                           avg_rating=avg_rating,
                           rating_distribution=rating_distribution,
                           meal_ratings=meal_ratings,
                           top_items=top_items,
                           low_items=low_items,
                           day_data=day_data,
                           recent_feedbacks=recent_feedbacks)
