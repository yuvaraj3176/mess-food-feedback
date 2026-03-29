"""
REST API routes for Mess Food Feedback System.
JSON endpoints for data access and integration.
Developed by: Member 4
"""
from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from sqlalchemy import func
from models import db, Feedback, MenuItem, User

api_bp = Blueprint('api', __name__)


@api_bp.route('/status')
def api_status():
    """API health check endpoint."""
    return jsonify({
        'status': 'ok',
        'app': 'Mess Food Feedback System',
        'version': '1.0.0',
        'endpoints': [
            'GET /api/status',
            'GET /api/ratings',
            'GET /api/ratings/avg',
            'GET /api/menu',
            'GET /api/stats',
            'POST /api/feedback'
        ]
    })


@api_bp.route('/ratings')
@login_required
def get_ratings():
    """GET — Retrieve all ratings with pagination."""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)

    feedbacks = Feedback.query.order_by(Feedback.created_at.desc()) \
        .paginate(page=page, per_page=min(per_page, 100), error_out=False)

    data = [{
        'id': f.id,
        'user': f.user.username,
        'menu_item': f.menu_item.name,
        'meal_type': f.menu_item.meal_type,
        'day': f.menu_item.day_of_week,
        'rating': f.rating,
        'comment': f.comment,
        'created_at': f.created_at.isoformat()
    } for f in feedbacks.items]

    return jsonify({
        'ratings': data,
        'total': feedbacks.total,
        'page': feedbacks.page,
        'pages': feedbacks.pages,
        'has_next': feedbacks.has_next
    })


@api_bp.route('/ratings/avg')
@login_required
def get_average_ratings():
    """GET — Average ratings per menu item."""
    results = db.session.query(
        MenuItem.id,
        MenuItem.name,
        MenuItem.meal_type,
        MenuItem.day_of_week,
        func.avg(Feedback.rating).label('avg_rating'),
        func.count(Feedback.id).label('review_count')
    ).outerjoin(Feedback, MenuItem.id == Feedback.menu_item_id) \
     .filter(MenuItem.is_active == True) \
     .group_by(MenuItem.id, MenuItem.name, MenuItem.meal_type, MenuItem.day_of_week) \
     .order_by(func.avg(Feedback.rating).desc()).all()

    data = [{
        'id': r.id,
        'name': r.name,
        'meal_type': r.meal_type,
        'day': r.day_of_week,
        'avg_rating': round(r.avg_rating, 1) if r.avg_rating else 0.0,
        'review_count': r.review_count
    } for r in results]

    return jsonify({'averages': data})


@api_bp.route('/menu')
@login_required
def get_menu():
    """GET — Retrieve weekly menu."""
    day = request.args.get('day', '')
    meal = request.args.get('meal', '')

    query = MenuItem.query.filter_by(is_active=True)
    if day:
        query = query.filter_by(day_of_week=day)
    if meal:
        query = query.filter_by(meal_type=meal)

    items = query.order_by(MenuItem.day_of_week, MenuItem.meal_type).all()

    data = [{
        'id': item.id,
        'name': item.name,
        'description': item.description,
        'meal_type': item.meal_type,
        'day_of_week': item.day_of_week,
        'avg_rating': item.average_rating(),
        'total_reviews': item.total_reviews()
    } for item in items]

    return jsonify({'menu': data, 'count': len(data)})


@api_bp.route('/stats')
@login_required
def get_stats():
    """GET — Dashboard statistics for real-time updates."""
    total_users = User.query.count()
    total_feedbacks = Feedback.query.count()
    total_menu_items = MenuItem.query.filter_by(is_active=True).count()

    avg_rating_result = db.session.query(func.avg(Feedback.rating)).scalar()
    avg_rating = round(avg_rating_result, 1) if avg_rating_result else 0.0

    # Rating distribution
    distribution = {}
    for star in range(1, 6):
        distribution[str(star)] = Feedback.query.filter_by(rating=star).count()

    # Meal type averages
    meal_avgs = db.session.query(
        MenuItem.meal_type,
        func.avg(Feedback.rating).label('avg')
    ).join(Feedback).group_by(MenuItem.meal_type).all()

    meal_data = {r.meal_type: round(r.avg, 1) for r in meal_avgs}

    # Day averages
    day_avgs = db.session.query(
        MenuItem.day_of_week,
        func.avg(Feedback.rating).label('avg')
    ).join(Feedback).group_by(MenuItem.day_of_week).all()

    day_data = {r.day_of_week: round(r.avg, 1) for r in day_avgs}

    return jsonify({
        'total_users': total_users,
        'total_feedbacks': total_feedbacks,
        'total_menu_items': total_menu_items,
        'avg_rating': avg_rating,
        'rating_distribution': distribution,
        'meal_averages': meal_data,
        'day_averages': day_data
    })


@api_bp.route('/feedback', methods=['POST'])
@login_required
def submit_feedback_api():
    """POST — Submit feedback via API."""
    data = request.get_json()

    if not data:
        return jsonify({'error': 'No JSON data provided'}), 400

    menu_item_id = data.get('menu_item_id')
    rating = data.get('rating')
    comment = data.get('comment', '')

    if not menu_item_id or not rating:
        return jsonify({'error': 'menu_item_id and rating are required'}), 400

    if not isinstance(rating, int) or rating < 1 or rating > 5:
        return jsonify({'error': 'Rating must be an integer between 1 and 5'}), 400

    menu_item = db.session.get(MenuItem, menu_item_id)
    if not menu_item:
        return jsonify({'error': 'Invalid menu_item_id'}), 404

    feedback = Feedback(
        user_id=current_user.id,
        menu_item_id=menu_item_id,
        rating=rating,
        comment=comment
    )

    try:
        db.session.add(feedback)
        db.session.commit()

        # Emit SocketIO event
        try:
            from app import socketio
            socketio.emit('new_feedback', {
                'menu_item': menu_item.name,
                'rating': rating,
                'user': current_user.username,
                'avg_rating': menu_item.average_rating()
            })
        except Exception:
            pass

        return jsonify({
            'success': True,
            'feedback_id': feedback.id,
            'message': 'Feedback submitted successfully'
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to submit feedback'}), 500
