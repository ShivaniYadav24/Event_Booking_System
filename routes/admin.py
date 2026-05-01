from flask import Blueprint, render_template, redirect, url_for, flash, session
from models import db, User, Event, Booking

admin = Blueprint('admin', __name__)

# Admin check karne ka function
def admin_required():
    if 'user_id' not in session or session.get('user_role') != 'admin':
        flash('Admin access required!')
        return False
    return True

# Admin dashboard
@admin.route('/admin')
def dashboard():
    if not admin_required():
        return redirect(url_for('auth.login'))

    total_users   = User.query.count()
    total_events  = Event.query.count()
    total_tickets = Booking.query.count()
    recent_users  = User.query.order_by(User.id.desc()).limit(5).all()
    recent_events = Event.query.order_by(Event.id.desc()).limit(5).all()

    return render_template('admin_dashboard.html',
        total_users=total_users,
        total_events=total_events,
        total_tickets=total_tickets,
        recent_users=recent_users,
        recent_events=recent_events
    )

# Saare users
@admin.route('/admin/users')
def all_users():
    if not admin_required():
        return redirect(url_for('auth.login'))
    users = User.query.all()
    return render_template('admin_users.html', users=users)

# User ko organizer banao
@admin.route('/admin/make-organizer/<int:user_id>')
def make_organizer(user_id):
    if not admin_required():
        return redirect(url_for('auth.login'))
    user = User.query.get_or_404(user_id)
    user.role = 'organizer'
    db.session.commit()
    flash(f'{user.name} is now an Organizer!')
    return redirect(url_for('admin.all_users'))


# User delete karo
@admin.route('/admin/delete-user/<int:user_id>')
def delete_user(user_id):
    if not admin_required():
        return redirect(url_for('auth.login'))
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash('User deleted successfully!')
    return redirect(url_for('admin.all_users'))

# Saare events
@admin.route('/admin/events')
def all_events():
    if not admin_required():
        return redirect(url_for('auth.login'))
    events = Event.query.all()
    return render_template('admin_events.html', events=events)

# Event delete karo
@admin.route('/admin/delete-event/<int:event_id>')
def delete_event(event_id):
    if not admin_required():
        return redirect(url_for('auth.login'))
    event = Event.query.get_or_404(event_id)
    # Pehle bookings delete karo
    Booking.query.filter_by(event_id=event_id).delete()
    db.session.commit()
    # Phir event delete karo
    db.session.delete(event)
    db.session.commit()
    flash('Event deleted successfully!')
    return redirect(url_for('admin.all_events'))