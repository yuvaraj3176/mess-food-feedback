"""
Database models for Mess Food Feedback System.
Defines User, MenuItem, and Feedback tables.
"""
from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
    """User model for students and admins."""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    full_name = db.Column(db.String(150), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='student')  # 'student' or 'admin'
    hostel = db.Column(db.String(100), default='')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    feedbacks = db.relationship('Feedback', backref='user', lazy='dynamic',
                                cascade='all, delete-orphan')

    def set_password(self, password):
        """Hash and set the user password."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Verify a password against the stored hash."""
        return check_password_hash(self.password_hash, password)

    def is_admin(self):
        """Check if user has admin role."""
        return self.role == 'admin'

    def __repr__(self):
        return f'<User {self.username}>'


class MenuItem(db.Model):
    """Menu item model for mess food items."""
    __tablename__ = 'menu_items'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, default='')
    meal_type = db.Column(db.String(20), nullable=False)  # 'breakfast', 'lunch', 'snacks', 'dinner'
    day_of_week = db.Column(db.String(15), nullable=False)  # 'Monday', 'Tuesday', etc.
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    feedbacks = db.relationship('Feedback', backref='menu_item', lazy='dynamic',
                                cascade='all, delete-orphan')

    def average_rating(self):
        """Calculate the average rating for this menu item."""
        ratings = [f.rating for f in self.feedbacks.all()]
        if not ratings:
            return 0.0
        return round(sum(ratings) / len(ratings), 1)

    def total_reviews(self):
        """Count total reviews for this menu item."""
        return self.feedbacks.count()

    def __repr__(self):
        return f'<MenuItem {self.name} ({self.meal_type} - {self.day_of_week})>'


class Feedback(db.Model):
    """Feedback model for food ratings and comments."""
    __tablename__ = 'feedbacks'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    menu_item_id = db.Column(db.Integer, db.ForeignKey('menu_items.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)  # 1 to 5
    comment = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f'<Feedback by User {self.user_id} - Rating: {self.rating}>'
