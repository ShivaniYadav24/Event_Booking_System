from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from models import db, Event
from datetime import datetime

organizer = Blueprint('organizer', __name__)


def organizer_required():
    if 'user_id' not in session:
        flash('Please login first!')
        return False
    if session.get('user_role') not in ['organizer', 'admin']:
        flash('Organizer access required!')
        return False
    return True


# Organizer dashboard
@organizer.route('/organizer')
def dashboard():
    if not organizer_required():
        return redirect(url_for('auth.login'))

    from models import Booking, User

    my_events = Event.query.filter_by(organizer_id=session['user_id']).all()

    events_data = []
    for event in my_events:
        bookings = Booking.query.filter_by(event_id=event.id).all()
        booking_details = []
        for booking in bookings:
            user = User.query.get(booking.user_id)
            booking_details.append({
                'name': user.name,
                'email': user.email,
                'ticket_id': booking.ticket_id,
                'booked_at': booking.booked_at,
                'status': booking.status
            })
        events_data.append({
            'event': event,
            'bookings': booking_details
        })

    return render_template('organizer_dashboard.html', events_data=events_data)


# Event create karo
@organizer.route('/organizer/create-event', methods=['GET', 'POST'])
def create_event():
    if not organizer_required():
        return redirect(url_for('auth.login'))
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        date = datetime.strptime(request.form['date'], '%Y-%m-%dT%H:%M')
        location = request.form['location']
        total_seats = int(request.form['total_seats'])
        new_event = Event(
            title=title,
            description=description,
            date=date,
            location=location,
            total_seats=total_seats,
            organizer_id=session['user_id']
        )
        db.session.add(new_event)
        db.session.commit()
        flash('Event created successfully!')
        return redirect(url_for('organizer.dashboard'))
    return render_template('create_event.html')


# Event edit karo
@organizer.route('/organizer/edit-event/<int:event_id>', methods=['GET', 'POST'])
def edit_event(event_id):
    if not organizer_required():
        return redirect(url_for('auth.login'))

    event = Event.query.get_or_404(event_id)

    if event.organizer_id != session['user_id']:
        flash('You can only edit your own events!')
        return redirect(url_for('organizer.dashboard'))

    if request.method == 'POST':
        event.title = request.form['title']
        event.description = request.form['description']
        event.date = datetime.strptime(request.form['date'], '%Y-%m-%dT%H:%M')
        event.location = request.form['location']
        event.total_seats = int(request.form['total_seats'])
        db.session.commit()
        flash('Event updated successfully!')
        return redirect(url_for('organizer.dashboard'))

    return render_template('create_event.html', event=event)


# Event delete karo
@organizer.route('/organizer/delete-event/<int:event_id>')
def delete_event(event_id):
    if not organizer_required():
        return redirect(url_for('auth.login'))
    event = Event.query.get_or_404(event_id)
    if event.organizer_id != session['user_id']:
        flash('You can only delete your own events!')
        return redirect(url_for('organizer.dashboard'))
    from models import Booking
    Booking.query.filter_by(event_id=event_id).delete()
    db.session.delete(event)
    db.session.commit()
    flash('Event deleted successfully!')
    return redirect(url_for('organizer.dashboard'))