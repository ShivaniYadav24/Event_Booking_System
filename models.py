from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id       = db.Column(db.Integer, primary_key=True)
    name     = db.Column(db.String(100), nullable=False)
    email    = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role     = db.Column(db.String(20), default='user')  # user / organizer / admin
    bookings = db.relationship('Booking', backref='user', lazy=True)

class Event(db.Model):
    id           = db.Column(db.Integer, primary_key=True)
    title        = db.Column(db.String(200), nullable=False)
    description  = db.Column(db.Text)
    date         = db.Column(db.DateTime, nullable=False)
    location     = db.Column(db.String(200))
    total_seats  = db.Column(db.Integer, nullable=False)
    booked_seats = db.Column(db.Integer, default=0)
    organizer_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    bookings     = db.relationship('Booking', backref='event', lazy=True)

class Booking(db.Model):
    id        = db.Column(db.Integer, primary_key=True)
    user_id   = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    event_id  = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)
    ticket_id = db.Column(db.String(50), unique=True)
    booked_at = db.Column(db.DateTime, default=datetime.utcnow)
    status    = db.Column(db.String(20), default='confirmed')