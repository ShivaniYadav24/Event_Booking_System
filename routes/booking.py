from flask import Blueprint, render_template, redirect, url_for, flash, session, current_app
from flask_mail import Mail, Message
from models import db, Booking, Event, User
import uuid

booking = Blueprint('booking', __name__)

def send_email(to, subject, body):
    try:
        from flask_mail import Mail, Message
        mail = Mail(current_app._get_current_object())
        msg = Message(subject=subject, recipients=[to], body=body)
        mail.send(msg)
        return True
    except Exception as e:
        print(f'Email error: {e}')
        return False

@booking.route('/book/<int:event_id>')
def book_event(event_id):
    event = Event.query.get_or_404(event_id)

    if event.booked_seats >= event.total_seats:
        flash('Sorry! No seats available.')
        return redirect(url_for('events.event_detail', event_id=event_id))

    if 'user_id' not in session:
        flash('Please login first to book an event!')
        return redirect(url_for('auth.login'))

    existing_booking = Booking.query.filter_by(
        user_id=session['user_id'],
        event_id=event_id
    ).first()

    if existing_booking:
        flash('You have already booked this event!')
        return redirect(url_for('events.event_detail', event_id=event_id))

    ticket_id = str(uuid.uuid4())[:8].upper()

    new_booking = Booking(
        user_id=session['user_id'],
        event_id=event_id,
        ticket_id=ticket_id
    )
    db.session.add(new_booking)
    event.booked_seats += 1
    db.session.commit()

    # Email bhejo
    user = User.query.get(session['user_id'])
    body = f'''
Dear {user.name},

Your booking has been confirmed!

Event Details:
--------------
Event Name  : {event.title}
Date & Time : {event.date.strftime('%d %B %Y, %I:%M %p')}
Location    : {event.location}
Ticket ID   : {ticket_id}
Status      : CONFIRMED

Please keep your Ticket ID safe for future reference.

Thank you for using EventX!

Best Regards,
EventX Team
    '''
    email_sent = send_email(user.email, '🎟️ Booking Confirmed — EventX', body)

    if email_sent:
        flash(f'Booking Successful! Ticket ID: {ticket_id} — Confirmation email sent!')
    else:
        flash(f'Booking Successful! Ticket ID: {ticket_id}')

    return redirect(url_for('booking.my_tickets'))

@booking.route('/my-tickets')
def my_tickets():
    if 'user_id' not in session:
        flash('Please login first!')
        return redirect(url_for('auth.login'))

    bookings = Booking.query.filter_by(user_id=session['user_id']).all()
    return render_template('my_tickets.html', bookings=bookings)

@booking.route('/cancel-booking/<int:booking_id>')
def cancel_booking(booking_id):
    if 'user_id' not in session:
        flash('Please login first!')
        return redirect(url_for('auth.login'))

    book = Booking.query.get_or_404(booking_id)

    if book.user_id != session['user_id']:
        flash('Unauthorized!')
        return redirect(url_for('booking.my_tickets'))

    event = Event.query.get(book.event_id)
    user = User.query.get(session['user_id'])

    # Cancel email bhejo
    body = f'''
Dear {user.name},

Your booking has been cancelled.

Cancelled Booking Details:
--------------------------
Event Name  : {event.title}
Date & Time : {event.date.strftime('%d %B %Y, %I:%M %p')}
Location    : {event.location}
Ticket ID   : {book.ticket_id}
Status      : CANCELLED

If this was a mistake, you can rebook the event.

Thank you for using EventX!

Best Regards,
EventX Team
    '''
    email_sent = send_email(user.email, '❌ Booking Cancelled — EventX', body)

    event.booked_seats -= 1
    db.session.delete(book)
    db.session.commit()

    if email_sent:
        flash('Booking cancelled! Cancellation email sent!')
    else:
        flash('Booking cancelled successfully!')

    return redirect(url_for('booking.my_tickets'))