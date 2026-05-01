from flask import Blueprint, render_template, redirect, url_for, flash, request
from models import db, Event
from datetime import datetime

events = Blueprint('events', __name__)


# Saare events dikhao with search & filter
@events.route('/events')
def all_events():
    search = request.args.get('search', '')
    location = request.args.get('location', '')

    query = Event.query

    if search:
        query = query.filter(Event.title.ilike(f'%{search}%'))

    if location:
        query = query.filter(Event.location.ilike(f'%{location}%'))

    all_events_list = query.order_by(Event.date.asc()).all()

    # Saare unique locations filter ke liye
    all_locations = db.session.query(Event.location).distinct().all()
    all_locations = [loc[0] for loc in all_locations]

    return render_template('events.html',
                           events=all_events_list,
                           search=search,
                           location=location,
                           all_locations=all_locations
                           )


# Event detail
@events.route('/event/<int:event_id>')
def event_detail(event_id):
    event = Event.query.get_or_404(event_id)
    return render_template('event_detail.html', event=event)


# Naya event banao (organizer)
@events.route('/create-event', methods=['GET', 'POST'])
def create_event():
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
            total_seats=total_seats
        )
        db.session.add(new_event)
        db.session.commit()

        flash('Event created successfully!')
        return redirect(url_for('events.all_events'))

    return render_template('create_event.html')