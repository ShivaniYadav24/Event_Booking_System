import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db
from models import User

with app.app_context():
    user = User.query.filter_by(email='shivani2473@gmail.com').first()
    user.role = 'admin'
    db.session.commit()
    print('Admin ban gayi!')