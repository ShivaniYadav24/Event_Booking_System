import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template
from models import db
from routes.auth import auth
from routes.events import events
from routes.booking import booking
from routes.admin import admin
from routes.organizer import organizer
from flask_mail import Mail

app = Flask(__name__)

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///events.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'mysecretkey123'

# Email configuration
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USE_SSL'] = False
app.config['MAIL_USERNAME'] = 'shivaniydv2472003@gmail.com'
app.config['MAIL_PASSWORD'] = 'pgvqegtrlwqzmokx'  # 16 digit password yahan daalo
app.config['MAIL_DEFAULT_SENDER'] = 'shivaniydv2472003@gmail.com'
app.config['MAIL_DEBUG'] = True


mail = Mail(app)

# Database initialize
db.init_app(app)

# Blueprint register karo
app.register_blueprint(auth)
app.register_blueprint(events)
app.register_blueprint(booking)
app.register_blueprint(admin)
app.register_blueprint(organizer)

# Tables create karo
with app.app_context():
    db.create_all()

@app.route('/')
def home():
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)