"""
Seed data script for Mess Food Feedback System.
Populates the database with sample users, menu items, and feedback.
Run: python seed_data.py
"""
import random
from datetime import datetime, timezone, timedelta
from app import create_app
from models import db, User, MenuItem, Feedback

app = create_app('development')


def seed_database():
    """Seed the database with sample data."""
    with app.app_context():
        print('\n🌱 Seeding database...\n')

        # Clear existing data
        print('   🗑️  Clearing existing data...')
        Feedback.query.delete()
        MenuItem.query.delete()
        User.query.delete()
        db.session.commit()

        # ======= CREATE USERS =======
        print('   👤 Creating users...')
        users = []

        # Admin user
        admin = User(
            username='admin',
            email='admin@college.edu',
            full_name='Admin User',
            hostel='Hostel A',
            role='admin'
        )
        admin.set_password('admin123')
        users.append(admin)

        # Student users
        student_data = [
            ('rahul_k', 'rahul@college.edu', 'Rahul Kumar', 'Hostel A'),
            ('priya_s', 'priya@college.edu', 'Priya Sharma', 'Hostel B'),
            ('amit_p', 'amit@college.edu', 'Amit Patel', 'Hostel C'),
            ('neha_g', 'neha@college.edu', 'Neha Gupta', 'Hostel D'),
            ('student', 'student@college.edu', 'Demo Student', 'Hostel A'),
            ('arjun_m', 'arjun@college.edu', 'Arjun Mishra', 'Hostel B'),
            ('sneha_r', 'sneha@college.edu', 'Sneha Reddy', 'Hostel C'),
            ('vikram_s', 'vikram@college.edu', 'Vikram Singh', 'Day Scholar'),
        ]

        for uname, email, fname, hostel in student_data:
            user = User(
                username=uname,
                email=email,
                full_name=fname,
                hostel=hostel,
                role='student'
            )
            user.set_password('password123')
            users.append(user)

        db.session.add_all(users)
        db.session.commit()
        print(f'   ✅ Created {len(users)} users')

        # ======= CREATE MENU ITEMS =======
        print('   🍽️  Creating menu items...')
        menu_data = [
            # Monday
            ('Idli & Sambar', 'Soft idli with hot sambar and chutney', 'breakfast', 'Monday'),
            ('Rice & Dal Fry', 'Steamed rice with dal fry and mixed veg', 'lunch', 'Monday'),
            ('Tea & Biscuits', 'Hot masala tea with cream biscuits', 'snacks', 'Monday'),
            ('Roti & Paneer Butter Masala', 'Fresh roti with rich paneer curry', 'dinner', 'Monday'),

            # Tuesday
            ('Poha & Jalebi', 'Flattened rice with sweet jalebi', 'breakfast', 'Tuesday'),
            ('Jeera Rice & Rajma', 'Cumin rice with kidney bean curry', 'lunch', 'Tuesday'),
            ('Samosa & Chai', 'Crispy samosa with masala chai', 'snacks', 'Tuesday'),
            ('Chapati & Chole', 'Whole wheat chapati with chickpea curry', 'dinner', 'Tuesday'),

            # Wednesday
            ('Dosa & Coconut Chutney', 'Crispy dosa with fresh coconut chutney', 'breakfast', 'Wednesday'),
            ('Veg Biryani', 'Fragrant vegetable biryani with raita', 'lunch', 'Wednesday'),
            ('Bread & Jam', 'Toast bread with mixed fruit jam', 'snacks', 'Wednesday'),
            ('Roti & Mix Veg', 'Fresh roti with mixed vegetable curry', 'dinner', 'Wednesday'),

            # Thursday
            ('Upma & Vada', 'Rava upma with crispy medu vada', 'breakfast', 'Thursday'),
            ('Rice & Sambar', 'Rice with drumstick sambar and papad', 'lunch', 'Thursday'),
            ('Pakora & Tea', 'Mixed vegetable pakora with hot tea', 'snacks', 'Thursday'),
            ('Paratha & Curd', 'Aloo paratha with fresh curd', 'dinner', 'Thursday'),

            # Friday
            ('Puri & Aloo Sabzi', 'Puffy puri with spiced potato curry', 'breakfast', 'Friday'),
            ('Lemon Rice & Rasam', 'Tangy lemon rice with hot rasam', 'lunch', 'Friday'),
            ('Cake & Juice', 'Fresh cake slice with fruit juice', 'snacks', 'Friday'),
            ('Naan & Dal Makhani', 'Tandoori naan with creamy dal makhani', 'dinner', 'Friday'),

            # Saturday
            ('Aloo Paratha & Pickle', 'Stuffed paratha with mango pickle', 'breakfast', 'Saturday'),
            ('Chicken Biryani / Veg Biryani', 'Special weekend biryani', 'lunch', 'Saturday'),
            ('Vada Pav & Chutney', 'Mumbai style vada pav', 'snacks', 'Saturday'),
            ('Roti & Egg Curry / Paneer', 'Choice of egg curry or paneer', 'dinner', 'Saturday'),

            # Sunday
            ('Chole Bhature', 'Fluffy bhature with spicy chole', 'breakfast', 'Sunday'),
            ('Special Thali', 'Full meals thali with sweet', 'lunch', 'Sunday'),
            ('Maggi & Cold Drink', 'Masala maggi with cold drink', 'snacks', 'Sunday'),
            ('Fried Rice & Manchurian', 'Indo-Chinese veg fried rice with manchurian', 'dinner', 'Sunday'),
        ]

        menu_items = []
        for name, desc, meal, day in menu_data:
            item = MenuItem(
                name=name,
                description=desc,
                meal_type=meal,
                day_of_week=day,
                is_active=True
            )
            menu_items.append(item)

        db.session.add_all(menu_items)
        db.session.commit()
        print(f'   ✅ Created {len(menu_items)} menu items')

        # ======= CREATE FEEDBACK =======
        print('   ⭐ Creating feedback entries...')
        students = User.query.filter_by(role='student').all()
        all_items = MenuItem.query.all()

        comments_good = [
            'Excellent taste! Really enjoyed it.',
            'Well cooked and fresh ingredients.',
            'One of the best meals this week!',
            'Good quantity and quality.',
            'Loved the seasoning!',
            'Fresh and hot, great job!',
            'Perfect balance of spices.',
        ]

        comments_avg = [
            'It was okay, nothing special.',
            'Average taste, could be better.',
            'Decent food, needs more variety.',
            'Quality was fine but portion was small.',
            'Could use more seasoning.',
        ]

        comments_bad = [
            'Not fresh, tasted stale.',
            'Too much oil and spice.',
            'Undercooked, not good at all.',
            'Very bland and tasteless.',
            'Portion size was too small.',
        ]

        feedbacks = []
        for student in students:
            # Each student rates 8-15 random items
            rated_items = random.sample(all_items, min(random.randint(8, 15), len(all_items)))
            for item in rated_items:
                rating = random.choices(
                    [1, 2, 3, 4, 5],
                    weights=[5, 10, 25, 35, 25],
                    k=1
                )[0]

                if rating >= 4:
                    comment = random.choice(comments_good)
                elif rating == 3:
                    comment = random.choice(comments_avg)
                else:
                    comment = random.choice(comments_bad)

                # Random date within the last 2 weeks
                random_days_ago = random.randint(0, 14)
                created = datetime.now(timezone.utc) - timedelta(days=random_days_ago,
                                                                  hours=random.randint(0, 12))

                fb = Feedback(
                    user_id=student.id,
                    menu_item_id=item.id,
                    rating=rating,
                    comment=comment if random.random() > 0.3 else '',
                    created_at=created
                )
                feedbacks.append(fb)

        db.session.add_all(feedbacks)
        db.session.commit()
        print(f'   ✅ Created {len(feedbacks)} feedback entries')

        # ======= SUMMARY =======
        print('\n' + '=' * 45)
        print('🎉 Database seeded successfully!')
        print('=' * 45)
        print(f'   👤 Users: {User.query.count()}')
        print(f'   🍽️  Menu Items: {MenuItem.query.count()}')
        print(f'   ⭐ Feedbacks: {Feedback.query.count()}')
        print()
        print('📋 Demo Login Credentials:')
        print('   Student: student@college.edu / password123')
        print('   Admin:   admin@college.edu / admin123')
        print('=' * 45 + '\n')


if __name__ == '__main__':
    seed_database()
