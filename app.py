# from flask import Flask, render_template, request, redirect, url_for,session, jsonify, flash

# from pymongo import MongoClient

# from werkzeug.security import generate_password_hash, check_password_hash

# from datetime import datetime

# from bson.objectid import ObjectId

# from bson.errors import InvalidId

# app = Flask(__name__)

# app.secret_key = 'raju123'

# # MongoDB connection

# client = MongoClient('mongodb+srv://rajshekarkaranam89:Rajukaranam%40123@cluster0.wqfcupc.mongodb.net/')

# db = client['travel_booking_db']

# # Collections

# users_collection = db['users']

# trains_collection = db['trains']

# bookings_collection = db['bookings']
# try:
#     client.admin.command('ping')
#     print("MongoDB connected successfully!")
# except Exception as e:
#     print("MongoDB connection failed:", e)
import os
from dotenv import load_dotenv

load_dotenv()

from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from bson.objectid import ObjectId
from bson.errors import InvalidId

app = Flask(__name__)

app.secret_key = os.getenv("FLASK_SECRET_KEY")


MONGO_URI = os.getenv("MONGO_URI", "").strip()

client = MongoClient(MONGO_URI)

db = client["travel_booking_db"]

users_collection = db["users"]
trains_collection = db["trains"]
bookings_collection = db["bookings"]



try:
    client.admin.command('ping')
    print("MongoDB connected successfully!")
except Exception as e:
    print("MongoDB connection failed:", e)


@app.route('/api/trains_search')

def api_trains_search():

    source = request.args.get('source')

    destination = request.args.get('destination')

    date = request.args.get('date')

    if not source or not destination or not date:

        return jsonify([])

    matching_trains = list(trains_collection.find({

        'source': source,

        'destination': destination,

        'date': date

    }))

    for train in matching_trains:

        train['_id'] = str(train['_id'])

    return jsonify(matching_trains)

@app.route('/bus')
def bus():

    if 'email' not in session:

        return redirect(url_for('login'))

    return render_template('bus.html')  # Make sure bus.html exists

@app.route('/final_confirm_booking', methods=['POST'])
def final_confirm_booking():
    if 'email' not in session:
        return jsonify(success=False, message='Please login again'), 401

    booking_data = session.get('pending_booking')
    if not booking_data:
        return jsonify(success=False, message='No pending booking found'), 400

    try:
        # Get selected seats from request
        selected_seats = request.json.get('selected_seats', '')
        booking_data['selected_seats'] = [seat.strip() for seat in selected_seats.split(',') if seat.strip()]

        booking_data['booking_date'] = datetime.now().isoformat()

        # Save booking
        bookings_collection.insert_one(booking_data)

        session.pop('pending_booking', None)

        return jsonify(success=True, message="Booking confirmed!", redirect=url_for('dashboard'))

    except Exception as e:
        return jsonify(success=False, message=f"Server error: {str(e)}"), 500



@app.route('/confirm_bus_details')

def confirm_bus_details():

    if 'email' not in session:

        return redirect(url_for('login'))

    name = request.args.get('name')

    source = request.args.get('source')

    destination = request.args.get('destination')

    time = request.args.get('time')

    bus_type = request.args.get('type')

    price_per_person = float(request.args.get('price'))

    travel_date = request.args.get('date')

    num_persons = int(request.args.get('persons'))

    bus_id = request.args.get('busId')


    total_price = price_per_person * num_persons

    booking_details = {

        'name': name,

        'source': source,

        'destination': destination,

        'time': time,

        'type': bus_type,

        'price_per_person': price_per_person,

        'travel_date': travel_date,

        'num_persons': num_persons,

        'total_price': total_price,

        'item_id': bus_id,

        'booking_type': 'bus',

        'user_email': session['email']

    }

    session['pending_booking'] = booking_details

    return render_template('confirm_bus_details.html',
booking=booking_details)

# --- Sample Data Insertion Functions ---

def insert_sample_train_data():

    if trains_collection.count_documents({}) == 0:

        sample_trains = [

            {"_id": ObjectId(), "name": "Duronto Express",
"train_number": "12285", "source": "Hyderabad", "destination": "Delhi",
"departure_time": "07:00 AM", "arrival_time": "05:00 AM (next day)",
"price": 1800, "date": "2025-07-10"},

            {"_id": ObjectId(), "name": "AP Express", "train_number":
"12723", "source": "Hyderabad", "destination": "Vijayawada",
"departure_time": "09:00 AM", "arrival_time": "03:00 PM", "price": 450,
"date": "2025-07-10"},

            {"_id": ObjectId(), "name": "Gouthami Express",
"train_number": "12737", "source": "Guntur", "destination": "Hyderabad",
"departure_time": "08:00 PM", "arrival_time": "06:00 AM (next day)",
"price": 600, "date": "2025-07-10"},

            {"_id": ObjectId(), "name": "Chennai Express",
"train_number": "12839", "source": "Bengaluru", "destination":
"Chennai", "departure_time": "10:30 AM", "arrival_time": "05:30 PM",
"price": 750, "date": "2025-07-11"},

            {"_id": ObjectId(), "name": "Mumbai Mail", "train_number":
"12101", "source": "Hyderabad", "destination": "Mumbai",
"departure_time": "06:00 PM", "arrival_time": "09:00 AM (next day)",
"price": 1200, "date": "2025-07-10"},

            {"_id": ObjectId(), "name": "Godavari Express",
"train_number": "12720", "source": "Vijayawada", "destination":
"Hyderabad", "departure_time": "05:00 PM", "arrival_time": "11:00 PM",
"price": 400, "date": "2025-07-10"},

        ]

        trains_collection.insert_many(sample_trains)

@app.route('/')

def index():

    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])

def register():

    if request.method == 'POST':
        name = request.form.get('name')

        email = request.form['email']

        password = request.form['password']

        if users_collection.find_one({'email': email}):

            flash('Email already exists!', 'error')

            return render_template('register.html')

        hashed_password = generate_password_hash(password)

        users_collection.insert_one({'email': email, 'password': hashed_password, 'username': name})

        flash('Registration successful! Please log in.', 'success')

        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])

def login():

    if 'username' in session:

        session.pop('username', None)

    if request.method == 'POST':

        email = request.form['email']

        password = request.form['password']

        user = users_collection.find_one({'email': email})

        if user and check_password_hash(user['password'], password):

            session['email'] = email

            flash('Logged in successfully!', 'success')

            return redirect(url_for('dashboard'))

        else:

            flash('Invalid email or password!', 'error')

            return render_template('login.html')

    return render_template('login.html')

@app.route('/logout')

def logout():

    session.pop('email', None)

    flash('You have been logged out.', 'info')

    return redirect(url_for('index'))
@app.route('/dashboard')
def dashboard():
    if 'email' not in session:
        return redirect(url_for('login'))

    user_email = session['email']

    # Fetch user details from MongoDB
    user = users_collection.find_one({'email': user_email})

    username = user.get('username') or user.get('name') or user_email if user else user_email

    print("USER FROM DATABASE:", user)
    print("DISPLAYED USERNAME:", username)

    user_bookings = list(
        bookings_collection.find(
            {'user_email': user_email}
        ).sort('booking_date', -1)
    )

    for booking in user_bookings:
        if isinstance(booking.get('_id'), ObjectId):
            booking['_id'] = str(booking['_id'])

    return render_template(
        'dashboard.html',
        username=username,
        bookings=user_bookings
    )
@app.route('/train')

def train():

    if 'email' not in session:

        return redirect(url_for('login'))

    return render_template('train.html')

@app.route('/confirm_train_details')

def confirm_train_details():

    if 'email' not in session:

        return redirect(url_for('login'))

    name = request.args.get('name')

    train_number = request.args.get('trainNumber')

    source = request.args.get('source')

    destination = request.args.get('destination')

    departure_time = request.args.get('departureTime')

    arrival_time = request.args.get('arrivalTime')

    price_per_person = float(request.args.get('price'))

    travel_date = request.args.get('date')

    num_persons = int(request.args.get('persons'))

    train_id = request.args.get('trainId')

    total_price = price_per_person * num_persons

    booking_details = {

        'name': name,

        'train_number': train_number,

        'source': source,

        'destination': destination,

        'departure_time': departure_time,

        'arrival_time': arrival_time,

        'price_per_person': price_per_person,

        'travel_date': travel_date,

        'num_persons': num_persons,

        'total_price': total_price,

        'item_id': train_id,

        'booking_type': 'train',

        'user_email': session['email']

    }

    session['pending_booking'] = booking_details

    return render_template('confirm_train_details.html',
booking=booking_details)

@app.route('/final_confirm_train_booking', methods=['POST'])

def final_confirm_train_booking():

    if 'email' not in session:

        return jsonify({'success': False, 'message': 'User not logged in', 'redirect': url_for('login')}), 401

    booking_data = session.pop('pending_booking', None)

    if not booking_data:

        return jsonify({'success': False, 'message': 'No pending bookingto confirm.'}), 400

    try:

        # Fetch already booked seats for this train and date

        existing_bookings = bookings_collection.find({

            'booking_type': 'train',

            'item_id': booking_data['item_id'],

            'travel_date': booking_data['travel_date']

        })

        booked_seats = set()

        for b in existing_bookings:

            if 'seats_display' in b:

                booked_seats.update(b['seats_display'].split(', '))

        # Generate available seat numbers (e.g., S1 to S100)

        all_seats = [f"S{i}" for i in range(1, 101)]

        available_seats = [seat for seat in all_seats if seat not in
booked_seats]

        if len(available_seats) < booking_data['num_persons']:

            return jsonify({'success': False, 'message': 'Not enough seats available'}), 400

        # Assign seats

        allocated_seats = available_seats[:booking_data['num_persons']]

        booking_data['seats_display'] = ', '.join(allocated_seats)

        booking_data['booking_date'] = datetime.now().isoformat()

        bookings_collection.insert_one(booking_data)

        flash('Train booking confirmed successfully!', 'success')

        return jsonify({

            'success': True,

            'message': 'Train booking confirmed successfully!',

            'redirect': url_for('dashboard')

        })

    except Exception as e:

        flash(f'Failed to confirm train booking: {str(e)}', 'error')

        return jsonify({'success': False, 'message': f'Failed to confirm train booking: {str(e)}'}), 500

@app.route('/cancel_booking', methods=['POST'])

def cancel_booking():

    if 'email' not in session:

        return redirect(url_for('login'))

    booking_id = request.form.get('booking_id')

    user_email = session['email']

    if not booking_id:

        flash("Error: Booking ID is missing for cancellation.", 'error')

        return redirect(url_for('dashboard'))

    try:

        obj_booking_id = ObjectId(booking_id)

        booking_to_cancel = bookings_collection.find_one({'_id':obj_booking_id, 'user_email': user_email})

        if booking_to_cancel:

            result = bookings_collection.delete_one({'_id':obj_booking_id, 'user_email': user_email})

            if result.deleted_count == 1:

                flash(f"Booking cancelled successfully!", 'success')

            else:

                flash(f"Booking not found or not authorized to cancel.",'error')

        else:

            flash(f"Booking not found or not authorized to cancel.",'error')
    except InvalidId:

        flash(f"Invalid booking ID format.", 'error')

    except Exception as e:

        flash(f"Failed to cancel booking: {str(e)}", 'error')
    return redirect(url_for('dashboard'))

@app.route('/hotel')

def hotel():

    return render_template('hotel.html')

@app.route('/confirm_hotel_details')

def confirm_hotel_details():

    booking = {

        'name':            request.args.get('name'),

        'location':        request.args.get('location'),

        'checkin_date':    request.args.get('checkin'),

        'checkout_date':   request.args.get('checkout'),

        'num_rooms':       int(request.args.get('rooms')),

        'num_guests':      int(request.args.get('guests')),

        'price_per_night': float(request.args.get('price')),

        'rating':          int(request.args.get('rating'))

    }

    # compute nights & total

    ci = datetime.fromisoformat(booking['checkin_date'])

    co = datetime.fromisoformat(booking['checkout_date'])

    nights = (co - ci).days

    booking['total_price'] = booking['price_per_night'] *booking['num_rooms'] * nights

    booking['nights'] = nights

    return render_template('confirm_hotel_details.html', booking=booking)

# Consume the form POST, save to Mongo, then redirect

@app.route('/confirm_hotel_booking', methods=['POST'])

def confirm_hotel_booking():

    if 'email' not in session:

        return redirect(url_for('login'))

    # pull values from the hidden inputs

    booking = {

        'booking_type':    'hotel',

        'name':            request.form['hotel_name'],

        'location':        request.form['location'],

        'checkin_date':    request.form['checkin'],

        'checkout_date':   request.form['checkout'],

        'num_rooms':       int(request.form['rooms']),

        'num_guests':      int(request.form['guests']),

        'price_per_night': float(request.form['price']),

        'rating':          int(request.form['rating']),

        'user_email':      session['email'],

        'booking_date':    datetime.now().isoformat()

    }

    # recompute total for safety

    ci = datetime.fromisoformat(booking['checkin_date'])

    co = datetime.fromisoformat(booking['checkout_date'])

    nights = (co - ci).days

    booking['total_price'] = booking['price_per_night'] *booking['num_rooms'] * nights

    bookings_collection.insert_one(booking)

    flash('Hotel booking confirmed successfully!', 'success')

    return redirect(url_for('dashboard'))

@app.route('/flight')

def flight():

    if 'email' not in session:

        return redirect(url_for('login'))

    return render_template('flight.html')

# Show confirmation page

@app.route('/confirm_flight_details')

def confirm_flight_details():

    # match the query-string keys from flight.html

    booking = {

        'flight_id':        request.args['flight_id'],

        'airline':          request.args['airline'],

        'flight_number':    request.args['flight_number'],

        'source':           request.args['source'],

        'destination':      request.args['destination'],

        'departure_time':   request.args['departure'],      # was'departure_time'

        'arrival_time':     request.args['arrival'],        # was'arrival_time'

        'travel_date':      request.args['date'],           # was'travel_date'

        'num_persons':      int(request.args['passengers']),# was'num_persons'

        'price_per_person': float(request.args['price']),   # was'price_per_person'

    }

    booking['total_price'] = booking['price_per_person'] *booking['num_persons']

    return render_template('confirm_flight_details.html', booking=booking)

# Handle final booking

@app.route('/confirm_flight_booking', methods=['POST'])

def confirm_flight_booking():

    if 'email' not in session:

        return redirect(url_for('login'))

    booking = {

        'booking_type':      'flight',

        'flight_id':         request.form['flight_id'],

        'airline':           request.form['airline'],

        'flight_number':     request.form['flight_number'],

        'source':            request.form['source'],

        'destination':       request.form['destination'],

        'departure_time':    request.form['departure_time'],

        'arrival_time':      request.form['arrival_time'],

        'travel_date':       request.form['travel_date'],

        'num_persons':       int(request.form['num_persons']),

        'price_per_person':  float(request.form['price_per_person']),

        'total_price':       float(request.form['total_price']),

        'user_email':        session['email'],

        'booking_date':      datetime.now().isoformat()

    }

    bookings_collection.insert_one(booking)

    flash('Flight booking confirmed successfully!', 'success')

    return redirect(url_for('dashboard'))

if __name__ == '__main__':

    insert_sample_train_data()

    app.run(debug=True,host='0.0.0.0',port=5000)