import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db
from models import User
from werkzeug.security import generate_password_hash

with app.app_context():
    # Check karo admin already exist karta hai ya nahi
    existing = User.query.filter_by(email='admin@gmail.com').first()
    if existing:
        print('Admin already exists!')
    else:
        admin_user = User(
            name='Admin',
            email='admin@gmail.com',
            password=generate_password_hash('admin123', method='pbkdf2:sha256'),
            role='admin'
        )
        db.session.add(admin_user)
        db.session.commit()
        print('Admin created successfully!')