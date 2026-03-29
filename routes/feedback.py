"""
Feedback routes for Mess Food Feedback System.
Handles CRUD operations for food ratings and comments.
Developed by: Member 3
"""
from datetime import datetime, timezone
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, Feedback, MenuItem

feedback_bp = Blueprint('feedback', __name__)


@feedback_bp.route('/submit', methods=['GET', 'POST'])
@login_required
def submit_feedback():
    """CREATE — Submit a new food rating and comment."""
    if request.method == 'POST':
        menu_item_id = request.form.get('menu_item_id', type=int)
        rating = request.form.get('rating', type=int)
        comment = request.form.get('comment', '').strip()

        # Validation
        if not menu_item_id:
            flash('Please select a food item to rate.', 'danger')
            return redirect(url_for('feedback.submit_feedback'))

        if not rating or rating < 1 or rating > 5:
            flash('Please select a rating between 1 and 5 stars.', 'danger')
            return redirect(url_for('feedback.submit_feedback'))

        menu_item = db.session.get(MenuItem, menu_item_id)
        if not menu_item:
            flash('Invalid menu item selected.', 'danger')
            return redirect(url_for('feedback.submit_feedback'))

        # Check if user already rated this item today
        today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
        existing = Feedback.query.filter(
            Feedback.user_id == current_user.id,
            Feedback.menu_item_id == menu_item_id,
            Feedback.created_at >= today_start
        ).first()

        if existing:
            flash('You have already rated this item today. You can edit your feedback instead.', 'warning')
            return redirect(url_for('feedback.my_feedback'))

        # Create new feedback
        feedback = Feedback(
            user_id=current_user.id,
            menu_item_id=menu_item_id,
            rating=rating,
            comment=comment
        )

        try:
            db.session.add(feedback)
            db.session.commit()

            # Emit SocketIO event for real-time dashboard update
            try:
                from app import socketio
                socketio.emit('new_feedback', {
                    'menu_item': menu_item.name,
                    'rating': rating,
                    'user': current_user.username,
                    'avg_rating': menu_item.average_rating()
                })

                # Check for low rating alert
                avg = menu_item.average_rating()
                if avg > 0 and avg <= 2.5:
                    socketio.emit('low_rating_alert', {
                        'menu_item': menu_item.name,
                        'avg_rating': avg,
                        'message': f'⚠️ Alert: {menu_item.name} has a low average rating of {avg}/5!'
                    })
                    # Console-logged email alert (demo mode)
                    print(f'\n📧 EMAIL ALERT: Low rating detected!')
                    print(f'   Item: {menu_item.name}')
                    print(f'   Average Rating: {avg}/5')
                    print(f'   To: messfeedback@college.edu')
                    print(f'   Subject: Low Food Rating Alert - {menu_item.name}\n')
            except Exception:
                pass  # SocketIO not critical

            flash(f'Thank you! Your rating for "{menu_item.name}" has been submitted. ⭐', 'success')
            return redirect(url_for('feedback.my_feedback'))

        except Exception as e:
            db.session.rollback()
            flash('Error submitting feedback. Please try again.', 'danger')

    # Get today's day name for filtering menu items
    today = datetime.now().strftime('%A')
    menu_items = MenuItem.query.filter_by(is_active=True).order_by(
        MenuItem.day_of_week, MenuItem.meal_type
    ).all()

    # Group by day
    today_items = [item for item in menu_items if item.day_of_week == today]
    other_items = [item for item in menu_items if item.day_of_week != today]

    return render_template('feedback.html',
                           today_items=today_items,
                           other_items=other_items,
                           today=today)


@feedback_bp.route('/my')
@login_required
def my_feedback():
    """READ — View all feedback submitted by the current user."""
    page = request.args.get('page', 1, type=int)
    feedbacks = Feedback.query.filter_by(user_id=current_user.id) \
        .order_by(Feedback.created_at.desc()) \
        .paginate(page=page, per_page=10, error_out=False)
    return render_template('my_feedback.html', feedbacks=feedbacks)


@feedback_bp.route('/edit/<int:feedback_id>', methods=['GET', 'POST'])
@login_required
def edit_feedback(feedback_id):
    """UPDATE — Edit an existing feedback entry."""
    feedback = db.session.get(Feedback, feedback_id)

    if not feedback:
        flash('Feedback not found.', 'danger')
        return redirect(url_for('feedback.my_feedback'))

    if feedback.user_id != current_user.id:
        flash('You can only edit your own feedback.', 'danger')
        return redirect(url_for('feedback.my_feedback'))

    if request.method == 'POST':
        new_rating = request.form.get('rating', type=int)
        new_comment = request.form.get('comment', '').strip()

        if not new_rating or new_rating < 1 or new_rating > 5:
            flash('Please select a valid rating.', 'danger')
            return render_template('feedback.html', edit_feedback=feedback,
                                   today_items=[], other_items=[], today='')

        feedback.rating = new_rating
        feedback.comment = new_comment
        feedback.updated_at = datetime.now(timezone.utc)

        try:
            db.session.commit()

            # Emit update for real-time dashboard
            try:
                from app import socketio
                socketio.emit('feedback_updated', {
                    'menu_item': feedback.menu_item.name,
                    'new_rating': new_rating,
                    'avg_rating': feedback.menu_item.average_rating()
                })
            except Exception:
                pass

            flash('Feedback updated successfully! ✅', 'success')
        except Exception:
            db.session.rollback()
            flash('Error updating feedback. Please try again.', 'danger')

        return redirect(url_for('feedback.my_feedback'))

    return render_template('feedback.html', edit_feedback=feedback,
                           today_items=[], other_items=[], today='')


@feedback_bp.route('/delete/<int:feedback_id>', methods=['POST'])
@login_required
def delete_feedback(feedback_id):
    """DELETE — Remove a feedback entry."""
    feedback = db.session.get(Feedback, feedback_id)

    if not feedback:
        flash('Feedback not found.', 'danger')
        return redirect(url_for('feedback.my_feedback'))

    if feedback.user_id != current_user.id and not current_user.is_admin():
        flash('You can only delete your own feedback.', 'danger')
        return redirect(url_for('feedback.my_feedback'))

    item_name = feedback.menu_item.name
    try:
        db.session.delete(feedback)
        db.session.commit()

        try:
            from app import socketio
            socketio.emit('feedback_deleted', {'menu_item': item_name})
        except Exception:
            pass

        flash(f'Feedback for "{item_name}" has been deleted.', 'info')
    except Exception:
        db.session.rollback()
        flash('Error deleting feedback. Please try again.', 'danger')

    return redirect(url_for('feedback.my_feedback'))
