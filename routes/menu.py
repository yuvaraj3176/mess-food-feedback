"""
Menu routes for Mess Food Feedback System.
Handles viewing weekly menu and admin CRUD for menu items.
Developed by: Member 3
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, MenuItem

menu_bp = Blueprint('menu', __name__)

DAYS_OF_WEEK = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
MEAL_TYPES = ['breakfast', 'lunch', 'snacks', 'dinner']


@menu_bp.route('/')
@login_required
def view_menu():
    """READ — View the weekly mess menu."""
    selected_day = request.args.get('day', '')
    selected_meal = request.args.get('meal', '')

    query = MenuItem.query.filter_by(is_active=True)

    if selected_day:
        query = query.filter_by(day_of_week=selected_day)
    if selected_meal:
        query = query.filter_by(meal_type=selected_meal)

    # Order by day of week (custom order) and meal type
    menu_items = query.order_by(MenuItem.day_of_week, MenuItem.meal_type).all()

    # Group items by day
    menu_by_day = {}
    for day in DAYS_OF_WEEK:
        menu_by_day[day] = [item for item in menu_items if item.day_of_week == day]

    return render_template('menu.html',
                           menu_by_day=menu_by_day,
                           days=DAYS_OF_WEEK,
                           meal_types=MEAL_TYPES,
                           selected_day=selected_day,
                           selected_meal=selected_meal)


@menu_bp.route('/manage')
@login_required
def manage_menu():
    """Admin: View all menu items for management."""
    if not current_user.is_admin():
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('menu.view_menu'))

    menu_items = MenuItem.query.order_by(MenuItem.day_of_week, MenuItem.meal_type).all()
    return render_template('manage_menu.html',
                           menu_items=menu_items,
                           days=DAYS_OF_WEEK,
                           meal_types=MEAL_TYPES)


@menu_bp.route('/add', methods=['POST'])
@login_required
def add_menu_item():
    """CREATE — Add a new menu item (Admin only)."""
    if not current_user.is_admin():
        flash('Access denied.', 'danger')
        return redirect(url_for('menu.view_menu'))

    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    meal_type = request.form.get('meal_type', '').strip()
    day_of_week = request.form.get('day_of_week', '').strip()

    if not name or not meal_type or not day_of_week:
        flash('Please fill in all required fields.', 'danger')
        return redirect(url_for('menu.manage_menu'))

    if meal_type not in MEAL_TYPES:
        flash('Invalid meal type.', 'danger')
        return redirect(url_for('menu.manage_menu'))

    if day_of_week not in DAYS_OF_WEEK:
        flash('Invalid day of week.', 'danger')
        return redirect(url_for('menu.manage_menu'))

    item = MenuItem(
        name=name,
        description=description,
        meal_type=meal_type,
        day_of_week=day_of_week
    )

    try:
        db.session.add(item)
        db.session.commit()
        flash(f'Menu item "{name}" added successfully! 🍽️', 'success')
    except Exception:
        db.session.rollback()
        flash('Error adding menu item.', 'danger')

    return redirect(url_for('menu.manage_menu'))


@menu_bp.route('/edit/<int:item_id>', methods=['POST'])
@login_required
def edit_menu_item(item_id):
    """UPDATE — Edit an existing menu item (Admin only)."""
    if not current_user.is_admin():
        flash('Access denied.', 'danger')
        return redirect(url_for('menu.view_menu'))

    item = db.session.get(MenuItem, item_id)
    if not item:
        flash('Menu item not found.', 'danger')
        return redirect(url_for('menu.manage_menu'))

    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    meal_type = request.form.get('meal_type', '').strip()
    day_of_week = request.form.get('day_of_week', '').strip()

    if not name or not meal_type or not day_of_week:
        flash('Please fill in all required fields.', 'danger')
        return redirect(url_for('menu.manage_menu'))

    item.name = name
    item.description = description
    item.meal_type = meal_type
    item.day_of_week = day_of_week

    try:
        db.session.commit()
        flash(f'Menu item "{name}" updated! ✅', 'success')
    except Exception:
        db.session.rollback()
        flash('Error updating menu item.', 'danger')

    return redirect(url_for('menu.manage_menu'))


@menu_bp.route('/delete/<int:item_id>', methods=['POST'])
@login_required
def delete_menu_item(item_id):
    """DELETE — Remove a menu item (Admin only)."""
    if not current_user.is_admin():
        flash('Access denied.', 'danger')
        return redirect(url_for('menu.view_menu'))

    item = db.session.get(MenuItem, item_id)
    if not item:
        flash('Menu item not found.', 'danger')
        return redirect(url_for('menu.manage_menu'))

    item_name = item.name
    try:
        db.session.delete(item)
        db.session.commit()
        flash(f'Menu item "{item_name}" deleted.', 'info')
    except Exception:
        db.session.rollback()
        flash('Error deleting menu item.', 'danger')

    return redirect(url_for('menu.manage_menu'))


@menu_bp.route('/toggle/<int:item_id>', methods=['POST'])
@login_required
def toggle_menu_item(item_id):
    """Toggle menu item active status (Admin only)."""
    if not current_user.is_admin():
        flash('Access denied.', 'danger')
        return redirect(url_for('menu.view_menu'))

    item = db.session.get(MenuItem, item_id)
    if not item:
        flash('Menu item not found.', 'danger')
        return redirect(url_for('menu.manage_menu'))

    item.is_active = not item.is_active
    status = 'activated' if item.is_active else 'deactivated'

    try:
        db.session.commit()
        flash(f'"{item.name}" has been {status}.', 'info')
    except Exception:
        db.session.rollback()
        flash('Error toggling menu item.', 'danger')

    return redirect(url_for('menu.manage_menu'))
