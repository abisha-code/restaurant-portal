from flask import Flask, render_template, request, redirect, url_for, jsonify, flash
from datetime import datetime, time as time_cls
from config import Config
from extensions import db

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

from models import Customer, Reservation

ALLOWED_STATUSES = ['yet_to_start', 'in_progress', 'resolved']


# ---------- VALIDATION HELPERS ----------

def validate_reservation_details(date_obj, time_obj, guests):
    errors = []

    if date_obj < datetime.utcnow().date():
        errors.append("Reservation date can't be in the past.")

    if date_obj.weekday() == 0:  # Monday == 0
        errors.append("We're closed on Mondays — please choose another day.")

    if not (time_cls(12, 0) <= time_obj <= time_cls(23, 0)):
        errors.append("Reservations are only available between 12:00 PM and 11:00 PM.")

    if guests < 1 or guests > 20:
        errors.append("Number of guests must be between 1 and 20.")

    return errors


# ---------- WEBSITE ROUTES (return HTML) ----------

@app.route('/')
def home():
    return render_template('home.html')


@app.route('/menu')
def menu():
    return render_template('menu.html')


@app.route('/reserve', methods=['GET', 'POST'])
def reserve():
    if request.method == 'POST':
        name = (request.form.get('name') or '').strip()
        email = (request.form.get('email') or '').strip().lower()
        phone = (request.form.get('phone') or '').strip()
        purpose = request.form.get('purpose')

        if not name or not email or not purpose:
            flash("Please fill in your name and email.")
            return redirect(url_for('reserve'))

        if len(name) > 100:
            flash("Name must be under 100 characters.")
            return redirect(url_for('reserve'))
        if len(email) > 100:
            flash("Email must be under 100 characters.")
            return redirect(url_for('reserve'))
        if len(phone) > 20:
            flash("Phone number must be under 20 characters.")
            return redirect(url_for('reserve'))

        message = None
        if purpose == 'contact':
            subject = (request.form.get('subject') or '').strip()
            body = (request.form.get('message') or '').strip()
            if not subject or not body:
                flash("Please fill in both the subject and message.")
                return redirect(url_for('reserve'))
            message = f"Subject: {subject}\n{body}"

        existing_customer = Customer.query.filter_by(email=email).first()

        if existing_customer:
            existing_customer.name = name
            existing_customer.phone = phone
            existing_customer.source = purpose
            if message:
                existing_customer.message = message
            db.session.commit()
            customer = existing_customer
        else:
            customer = Customer(name=name, email=email, phone=phone, source=purpose, message=message)
            db.session.add(customer)
            try:
                db.session.commit()
            except Exception:
                db.session.rollback()
                flash("Something went wrong saving your details. Please try again.")
                return redirect(url_for('reserve'))

        if purpose == 'reservation':
            date_str = request.form.get('date')
            time_str = request.form.get('time')
            guests_str = request.form.get('guests')

            if not date_str or not time_str or not guests_str:
                flash("Please provide a date, time, and number of guests.")
                return redirect(url_for('reserve'))

            try:
                reservation_date = datetime.strptime(date_str, '%Y-%m-%d').date()
                reservation_time = datetime.strptime(time_str, '%H:%M').time()
                guests = int(guests_str)
            except ValueError:
                flash("Please enter a valid date, time, and number of guests.")
                return redirect(url_for('reserve'))

            errors = validate_reservation_details(reservation_date, reservation_time, guests)
            if errors:
                for e in errors:
                    flash(e)
                return redirect(url_for('reserve'))

            duplicate = Reservation.query.filter_by(
                customer_id=customer.id,
                date=reservation_date,
                time=reservation_time
            ).first()

            if not duplicate:
                new_reservation = Reservation(
                    customer_id=customer.id,
                    date=reservation_date,
                    time=reservation_time,
                    guests=guests
                )
                db.session.add(new_reservation)
                db.session.commit()

        return redirect(url_for('thank_you'))

    return render_template('reserve.html')


@app.route('/thank-you')
def thank_you():
    return render_template('thank_you.html')


@app.route('/admin')
def admin():
    all_customers = Customer.query.order_by(Customer.created_at.desc()).all()

    total_customers = len(all_customers)
    total_reservations = Reservation.query.count()
    reservation_customers = Customer.query.filter_by(source='reservation').count()
    contact_customers = Customer.query.filter_by(source='contact').count()
    signup_customers = Customer.query.filter_by(source='signup').count()

    return render_template(
        'admin.html',
        customers=all_customers,
        total_customers=total_customers,
        total_reservations=total_reservations,
        reservation_customers=reservation_customers,
        contact_customers=contact_customers,
        signup_customers=signup_customers
    )


@app.route('/admin/update-status/<int:customer_id>', methods=['POST'])
def update_status(customer_id):
    customer = Customer.query.get(customer_id)
    new_status = request.form.get('status')

    if customer and new_status in ALLOWED_STATUSES:
        customer.status = new_status
        db.session.commit()
    else:
        flash("Invalid status update.")

    return redirect(url_for('admin'))


# ---------- API ROUTES (return JSON) ----------

@app.route('/api/customers', methods=['GET'])
def api_get_customers():
    all_customers = Customer.query.all()
    result = [customer.to_dict() for customer in all_customers]
    return jsonify(result)


@app.route('/api/customers/<int:customer_id>', methods=['GET'])
def api_get_single_customer(customer_id):
    customer = Customer.query.get(customer_id)
    if customer is None:
        return jsonify({'error': 'Customer not found'}), 404
    return jsonify(customer.to_dict())


@app.route('/api/customers', methods=['POST'])
def api_create_customer():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({'error': 'Request body must be valid JSON'}), 400

    name = (data.get('name') or '').strip()
    email = (data.get('email') or '').strip().lower()
    phone = (data.get('phone') or '').strip()
    source = data.get('source', 'api')

    if not name or not email:
        return jsonify({'error': 'name and email are required'}), 400
    if len(name) > 100:
        return jsonify({'error': 'name must be under 100 characters'}), 400
    if len(email) > 100:
        return jsonify({'error': 'email must be under 100 characters'}), 400
    if len(phone) > 20:
        return jsonify({'error': 'phone must be under 20 characters'}), 400

    existing = Customer.query.filter_by(email=email).first()
    if existing:
        return jsonify({
            'error': f'A customer with email {email} already exists',
            'existing_customer_id': existing.id
        }), 409

    try:
        new_customer = Customer(name=name, email=email, phone=phone, source=source)
        db.session.add(new_customer)
        db.session.commit()
        return jsonify(new_customer.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Could not create customer', 'details': str(e)}), 500


@app.route('/api/reservations', methods=['GET'])
def api_get_reservations():
    all_reservations = Reservation.query.all()
    result = [res.to_dict() for res in all_reservations]
    return jsonify(result)


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)