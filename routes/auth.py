"""
Authentication routes for Mess Food Feedback System.
Handles user registration, login, logout, and profile management.
Developed by: Member 2
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration page and handler."""
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        full_name = request.form.get('full_name', '').strip()
        hostel = request.form.get('hostel', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        # Validation
        errors = []
        if not username or len(username) < 3:
            errors.append('Username must be at least 3 characters.')
        if not email or '@' not in email:
            errors.append('Please enter a valid email address.')
        if not full_name or len(full_name) < 2:
            errors.append('Please enter your full name.')
        if not password or len(password) < 6:
            errors.append('Password must be at least 6 characters.')
        if password != confirm_password:
            errors.append('Passwords do not match.')

        # Check if username or email already exists
        if User.query.filter_by(username=username).first():
            errors.append('Username already taken. Please choose another.')
        if User.query.filter_by(email=email).first():
            errors.append('Email already registered. Please login instead.')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('register.html',
                                   username=username, email=email,
                                   full_name=full_name, hostel=hostel)

        # Create new user
        user = User(
            username=username,
            email=email,
            full_name=full_name,
            hostel=hostel,
            role='student'
        )
        user.set_password(password)

        try:
            db.session.add(user)
            db.session.commit()
            flash('Registration successful! Please login with your credentials.', 'success')
            return redirect(url_for('auth.login'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred during registration. Please try again.', 'danger')
            return render_template('register.html',
                                   username=username, email=email,
                                   full_name=full_name, hostel=hostel)

    return render_template('register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login page and handler."""
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = request.form.get('remember') == 'on'

        if not email or not password:
            flash('Please enter both email and password.', 'danger')
            return render_template('login.html', email=email)

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user, remember=remember)
            flash(f'Welcome back, {user.full_name}! 🎉', 'success')
            # Redirect to the page user was trying to access
            next_page = request.args.get('next')
            return redirect(next_page or url_for('index'))
        else:
            flash('Invalid email or password. Please try again.', 'danger')
            return render_template('login.html', email=email)

    return render_template('login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """Log out the current user."""
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('index'))


@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """User profile page with update functionality."""
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        hostel = request.form.get('hostel', '').strip()
        current_password = request.form.get('current_password', '')
        new_password = request.form.get('new_password', '')
        confirm_new_password = request.form.get('confirm_new_password', '')

        # Update basic info
        if full_name and len(full_name) >= 2:
            current_user.full_name = full_name
        if hostel is not None:
            current_user.hostel = hostel

        # Change password if requested
        if new_password:
            if not current_user.check_password(current_password):
                flash('Current password is incorrect.', 'danger')
                return render_template('profile.html')
            if len(new_password) < 6:
                flash('New password must be at least 6 characters.', 'danger')
                return render_template('profile.html')
            if new_password != confirm_new_password:
                flash('New passwords do not match.', 'danger')
                return render_template('profile.html')
            current_user.set_password(new_password)

        try:
            db.session.commit()
            flash('Profile updated successfully! ✅', 'success')
        except Exception:
            db.session.rollback()
            flash('Error updating profile. Please try again.', 'danger')

        return redirect(url_for('auth.profile'))

    # Count user's feedback
    feedback_count = current_user.feedbacks.count() if current_user.feedbacks else 0
    return render_template('profile.html', feedback_count=feedback_count)


@auth_bp.route('/delete-account', methods=['POST'])
@login_required
def delete_account():
    """Delete the current user's account (CRUD - Delete)."""
    password = request.form.get('password', '')

    if not current_user.check_password(password):
        flash('Incorrect password. Account not deleted.', 'danger')
        return redirect(url_for('auth.profile'))

    try:
        db.session.delete(current_user)
        db.session.commit()
        flash('Your account has been deleted.', 'info')
        return redirect(url_for('index'))
    except Exception:
        db.session.rollback()
        flash('Error deleting account. Please try again.', 'danger')
        return redirect(url_for('auth.profile'))
