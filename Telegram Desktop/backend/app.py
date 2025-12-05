"""
Flask Backend Application for SmartClinic
"""
from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
from functools import wraps
from datetime import datetime
from bson import ObjectId
import jwt
import os

from config import config
from models import Database, hash_password, verify_password, serialize_doc

# Google Gemini AI
try:
    from google import genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    print("Warning: google-genai not installed. Chatbot will use fallback responses.")

# Initialize Flask app
app = Flask(__name__, template_folder='../templates', static_folder='../static')

# Load configuration
env = os.environ.get('FLASK_ENV', 'development')
app.config.from_object(config[env])

# Enable CORS
CORS(app, origins=['*'], supports_credentials=True)

# Initialize database
db = Database(app.config['MONGODB_URI'], app.config['DATABASE_NAME'])

# JWT Token decorator
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({'success': False, 'message': 'Token is missing'}), 401
        
        try:
            # Remove 'Bearer ' prefix if present
            if token.startswith('Bearer '):
                token = token[7:]
            
            data = jwt.decode(token, app.config['JWT_SECRET_KEY'], algorithms=['HS256'])
            current_user = {
                'id': data['user_id'],
                'type': data['user_type'],
                'email': data.get('email'),
                'name': data.get('name')
            }
        except jwt.ExpiredSignatureError:
            return jsonify({'success': False, 'message': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'success': False, 'message': 'Invalid token'}), 401
        
        return f(current_user, *args, **kwargs)
    
    return decorated


# Generate JWT token
def generate_token(user_id, user_type, email, name):
    payload = {
        'user_id': str(user_id),
        'user_type': user_type,
        'email': email,
        'name': name,
        'exp': datetime.utcnow().timestamp() + app.config['JWT_ACCESS_TOKEN_EXPIRES']
    }
    return jwt.encode(payload, app.config['JWT_SECRET_KEY'], algorithm='HS256')


# ==================== Template Routes ====================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login.html')
def login():
    return render_template('login.html')

@app.route('/register.html')
def register():
    return render_template('register.html')

@app.route('/booking.html')
def booking():
    return render_template('booking.html')

@app.route('/doctor.html')
def doctor():
    return render_template('doctor.html')

@app.route('/index.html')
def index_html():
    return render_template('index.html')


# ==================== Authentication Routes ====================

@app.route('/api/auth/login', methods=['POST'])
@app.route('/api/login', methods=['POST'])  # Alias for frontend compatibility
def api_login():
    """Login for both patients and doctors"""
    data = request.get_json()
    
    user_type = data.get('user_type', 'patient')
    email = data.get('email')
    doctor_name = data.get('doctor_name')
    password = data.get('password')
    
    if not password:
        return jsonify({'success': False, 'message': 'كلمة المرور مطلوبة'}), 400
    
    user = None
    
    if user_type == 'patient':
        if not email:
            return jsonify({'success': False, 'message': 'البريد الإلكتروني مطلوب'}), 400
        user = db.patients.find_one({'email': email.lower()})
        if not user:
            return jsonify({'success': False, 'message': 'البريد الإلكتروني غير مسجل'}), 401
    else:  # doctor
        if not doctor_name:
            return jsonify({'success': False, 'message': 'اسم الطبيب مطلوب'}), 400
        user = db.doctors.find_one({'name': doctor_name})
        if not user:
            return jsonify({'success': False, 'message': 'اسم الطبيب غير مسجل'}), 401
    
    # Verify password
    if not verify_password(password, user['password']):
        return jsonify({'success': False, 'message': 'كلمة المرور غير صحيحة'}), 401
    
    # Generate token
    token = generate_token(user['_id'], user_type, user.get('email', ''), user['name'])
    
    # Prepare user data (exclude password)
    user_data = serialize_doc(user)
    del user_data['password']
    user_data['type'] = user_type
    
    return jsonify({
        'success': True,
        'message': 'تم تسجيل الدخول بنجاح',
        'token': token,
        'user': user_data
    })


@app.route('/api/auth/register', methods=['POST'])
@app.route('/api/register', methods=['POST'])  # Alias for frontend compatibility
def api_register():
    """Register new patient"""
    data = request.get_json()
    
    # Validate required fields
    required_fields = ['firstName', 'lastName', 'email', 'phone', 'birthDate', 'gender', 'governorate', 'password']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'success': False, 'message': f'حقل {field} مطلوب'}), 400
    
    email = data['email'].lower()
    
    # Check if email already exists
    existing = db.patients.find_one({'email': email})
    if existing:
        return jsonify({'success': False, 'message': 'البريد الإلكتروني مسجل بالفعل'}), 400
    
    # Create new patient
    new_patient = {
        'name': f"{data['firstName']} {data['lastName']}",
        'email': email,
        'password': hash_password(data['password']),
        'phone': data['phone'],
        'birth_date': data['birthDate'],
        'gender': data['gender'],
        'governorate': data['governorate'],
        'status': 'active',
        'created_at': datetime.utcnow(),
        'updated_at': datetime.utcnow()
    }
    
    result = db.patients.insert_one(new_patient)
    new_patient['_id'] = result.inserted_id
    
    # Generate token
    token = generate_token(new_patient['_id'], 'patient', email, new_patient['name'])
    
    # Prepare response
    user_data = serialize_doc(new_patient)
    del user_data['password']
    user_data['type'] = 'patient'
    
    return jsonify({
        'success': True,
        'message': f"تم إنشاء حسابك بنجاح! مرحباً بك {new_patient['name']}",
        'token': token,
        'user': user_data
    }), 201


@app.route('/api/auth/me', methods=['GET'])
@token_required
def get_current_user(current_user):
    """Get current logged-in user info"""
    if current_user['type'] == 'patient':
        user = db.patients.find_one({'_id': ObjectId(current_user['id'])})
    else:
        user = db.doctors.find_one({'_id': ObjectId(current_user['id'])})
    
    if not user:
        return jsonify({'success': False, 'message': 'User not found'}), 404
    
    user_data = serialize_doc(user)
    del user_data['password']
    user_data['type'] = current_user['type']
    
    return jsonify({'success': True, 'user': user_data})


# ==================== Doctors Routes ====================

@app.route('/api/doctors', methods=['GET'])
def get_doctors():
    """Get all doctors or filter by branch/specialty"""
    branch = request.args.get('branch')
    specialty = request.args.get('specialty')
    
    query = {'available': True}
    
    if branch:
        query['branch'] = branch
    if specialty:
        query['specialty'] = specialty
    
    doctors = list(db.doctors.find(query, {'password': 0}))
    
    return jsonify({
        'success': True,
        'doctors': [serialize_doc(d) for d in doctors]
    })


@app.route('/api/doctors/list', methods=['GET'])
def get_doctors_list():
    """Get list of all doctors for dropdown (name and basic info)"""
    doctors = list(db.doctors.find({'available': True}, {'name': 1, 'specialty': 1, 'branch': 1}))
    
    return jsonify({
        'success': True,
        'doctors': [serialize_doc(d) for d in doctors]
    })


@app.route('/api/doctors/<doctor_id>', methods=['GET'])
def get_doctor(doctor_id):
    """Get single doctor by ID"""
    try:
        doctor = db.doctors.find_one({'_id': ObjectId(doctor_id)}, {'password': 0})
    except:
        return jsonify({'success': False, 'message': 'Invalid doctor ID'}), 400
    
    if not doctor:
        return jsonify({'success': False, 'message': 'Doctor not found'}), 404
    
    return jsonify({'success': True, 'doctor': serialize_doc(doctor)})


@app.route('/api/doctors/by-branch-specialty', methods=['GET'])
def get_doctors_by_branch_specialty():
    """Get doctors grouped by branch and specialty (for booking form)"""
    doctors = list(db.doctors.find({'available': True}, {'password': 0}))
    
    # Group doctors by branch and specialty
    result = {}
    for doc in doctors:
        branch = doc['branch']
        specialty = doc['specialty']
        
        if branch not in result:
            result[branch] = {}
        
        if specialty not in result[branch]:
            result[branch][specialty] = []
        
        result[branch][specialty].append({
            'name': doc['name'],
            'price': doc['price'],
            'image': doc.get('image', '👨‍⚕️'),
            '_id': str(doc['_id'])
        })
    
    return jsonify({'success': True, 'data': result})


# ==================== Branches Routes ====================

@app.route('/api/branches', methods=['GET'])
def get_branches():
    """Get all branches"""
    branches = list(db.branches.find({'active': True}))
    
    return jsonify({
        'success': True,
        'branches': [serialize_doc(b) for b in branches]
    })


@app.route('/api/branches/<branch_id>', methods=['GET'])
def get_branch(branch_id):
    """Get single branch by ID"""
    try:
        branch = db.branches.find_one({'_id': ObjectId(branch_id)})
    except:
        return jsonify({'success': False, 'message': 'Invalid branch ID'}), 400
    
    if not branch:
        return jsonify({'success': False, 'message': 'Branch not found'}), 404
    
    return jsonify({'success': True, 'branch': serialize_doc(branch)})


# ==================== Specialties Routes ====================

@app.route('/api/specialties', methods=['GET'])
def get_specialties():
    """Get all specialties"""
    specialties = list(db.specialties.find({'active': True}))
    
    return jsonify({
        'success': True,
        'specialties': [serialize_doc(s) for s in specialties]
    })


@app.route('/api/specialties/by-branch/<branch_name>', methods=['GET'])
def get_specialties_by_branch(branch_name):
    """Get specialties available in a branch"""
    branch = db.branches.find_one({'name': branch_name})
    
    if not branch:
        return jsonify({'success': False, 'message': 'Branch not found'}), 404
    
    return jsonify({
        'success': True,
        'specialties': branch.get('specialties', [])
    })


# ==================== Bookings Routes ====================

@app.route('/api/bookings', methods=['POST'])
@app.route('/api/appointments', methods=['POST'])  # Alias for frontend compatibility
@token_required
def create_booking(current_user):
    """Create a new booking"""
    data = request.get_json()
    
    # Validate required fields
    required_fields = ['doctor_name', 'branch', 'specialty', 'date', 'time', 'payment_method']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'success': False, 'message': f'حقل {field} مطلوب'}), 400
    
    # Get doctor info
    doctor = db.doctors.find_one({'name': data['doctor_name'], 'branch': data['branch']})
    if not doctor:
        return jsonify({'success': False, 'message': 'الطبيب غير موجود'}), 400
    
    # التحقق من عدم وجود حجز مسبق لنفس الطبيب في نفس التاريخ والوقت
    existing_booking = db.bookings.find_one({
        'doctor_name': data['doctor_name'],
        'branch': data['branch'],
        'date': data['date'],
        'time': data['time'],
        'status': {'$ne': 'cancelled'}  # تجاهل الحجوزات الملغية
    })
    
    if existing_booking:
        return jsonify({
            'success': False, 
            'message': 'هذا الموعد محجوز بالفعل. يرجى اختيار موعد آخر.'
        }), 400
    
    # Get patient info
    if current_user['type'] == 'patient':
        patient = db.patients.find_one({'_id': ObjectId(current_user['id'])})
    else:
        return jsonify({'success': False, 'message': 'Only patients can create bookings'}), 403
    
    # Create booking
    new_booking = {
        'patient_id': patient['_id'],
        'patient_name': data.get('name', patient['name']),
        'patient_email': data.get('email', patient['email']),
        'patient_phone': data.get('phone', patient.get('phone', '')),
        'doctor_id': doctor['_id'],
        'doctor_name': doctor['name'],
        'branch': data['branch'],
        'specialty': data['specialty'],
        'price': doctor['price'],
        'date': data['date'],
        'time': data['time'],
        'payment_method': data['payment_method'],
        'payment_status': 'مدفوع' if data['payment_method'] != 'نقداً في العيادة' else 'غير مدفوع',
        'status': 'pending',
        'medical_report': None,
        'created_at': datetime.utcnow(),
        'updated_at': datetime.utcnow()
    }
    
    result = db.bookings.insert_one(new_booking)
    new_booking['_id'] = result.inserted_id
    
    return jsonify({
        'success': True,
        'message': 'تم الحجز بنجاح',
        'booking': serialize_doc(new_booking)
    }), 201


@app.route('/api/bookings', methods=['GET'])
@app.route('/api/appointments', methods=['GET'])  # Alias for frontend compatibility
@token_required
def get_bookings(current_user):
    """Get bookings for current user (patient or doctor)"""
    # Check for query parameter filter
    doctor_filter = request.args.get('doctor')
    
    if doctor_filter:
        # Filter by doctor name
        bookings = list(db.bookings.find({'doctor_name': doctor_filter}))
    elif current_user['type'] == 'patient':
        bookings = list(db.bookings.find({'patient_id': ObjectId(current_user['id'])}))
    else:  # doctor
        doctor = db.doctors.find_one({'_id': ObjectId(current_user['id'])})
        bookings = list(db.bookings.find({
            'doctor_name': doctor['name'],
            'branch': doctor['branch']
        }))
    
    # Return bookings list directly for frontend compatibility
    return jsonify([serialize_doc(b) for b in bookings])


@app.route('/api/bookings/<booking_id>', methods=['GET'])
@token_required
def get_booking(current_user, booking_id):
    """Get single booking by ID"""
    try:
        booking = db.bookings.find_one({'_id': ObjectId(booking_id)})
    except:
        return jsonify({'success': False, 'message': 'Invalid booking ID'}), 400
    
    if not booking:
        return jsonify({'success': False, 'message': 'Booking not found'}), 404
    
    return jsonify({'success': True, 'booking': serialize_doc(booking)})


@app.route('/api/bookings/<booking_id>', methods=['PUT'])
@app.route('/api/appointments/<booking_id>', methods=['PUT'])  # Alias for frontend compatibility
@token_required
def update_booking(current_user, booking_id):
    """Update a booking (status, medical report, etc.)"""
    try:
        booking = db.bookings.find_one({'_id': ObjectId(booking_id)})
    except:
        return jsonify({'success': False, 'message': 'Invalid booking ID'}), 400
    
    if not booking:
        return jsonify({'success': False, 'message': 'Booking not found'}), 404
    
    data = request.get_json()
    
    # Build update object
    update_data = {'updated_at': datetime.utcnow()}
    
    if 'status' in data:
        update_data['status'] = data['status']
    
    if 'payment_status' in data:
        update_data['payment_status'] = data['payment_status']
    
    if 'medical_report' in data:
        medical_report = data['medical_report']
        medical_report['report_date'] = datetime.utcnow()
        update_data['medical_report'] = medical_report
    
    db.bookings.update_one(
        {'_id': ObjectId(booking_id)},
        {'$set': update_data}
    )
    
    updated_booking = db.bookings.find_one({'_id': ObjectId(booking_id)})
    
    return jsonify({
        'success': True,
        'message': 'تم تحديث الحجز بنجاح',
        'booking': serialize_doc(updated_booking)
    })


@app.route('/api/bookings/<booking_id>', methods=['DELETE'])
@token_required
def delete_booking(current_user, booking_id):
    """Cancel/delete a booking"""
    try:
        booking = db.bookings.find_one({'_id': ObjectId(booking_id)})
    except:
        return jsonify({'success': False, 'message': 'Invalid booking ID'}), 400
    
    if not booking:
        return jsonify({'success': False, 'message': 'Booking not found'}), 404
    
    # Soft delete - just change status
    db.bookings.update_one(
        {'_id': ObjectId(booking_id)},
        {'$set': {'status': 'cancelled', 'updated_at': datetime.utcnow()}}
    )
    
    return jsonify({'success': True, 'message': 'تم إلغاء الحجز بنجاح'})


@app.route('/api/bookings/<booking_id>/complete', methods=['POST'])
@token_required
def complete_booking(current_user, booking_id):
    """Mark booking as completed with medical report"""
    if current_user['type'] != 'doctor':
        return jsonify({'success': False, 'message': 'Only doctors can complete bookings'}), 403
    
    try:
        booking = db.bookings.find_one({'_id': ObjectId(booking_id)})
    except:
        return jsonify({'success': False, 'message': 'Invalid booking ID'}), 400
    
    if not booking:
        return jsonify({'success': False, 'message': 'Booking not found'}), 404
    
    data = request.get_json()
    
    update_data = {
        'status': 'completed',
        'updated_at': datetime.utcnow()
    }
    
    if data.get('medical_report'):
        update_data['medical_report'] = {
            'diagnosis': data['medical_report'].get('diagnosis', ''),
            'tests': data['medical_report'].get('tests', []),
            'prescription': data['medical_report'].get('prescription', ''),
            'notes': data['medical_report'].get('notes', ''),
            'report_date': datetime.utcnow()
        }
    
    db.bookings.update_one(
        {'_id': ObjectId(booking_id)},
        {'$set': update_data}
    )
    
    updated_booking = db.bookings.find_one({'_id': ObjectId(booking_id)})
    
    return jsonify({
        'success': True,
        'message': 'تم إنهاء الكشف بنجاح',
        'booking': serialize_doc(updated_booking)
    })


# ==================== Patient Routes ====================

@app.route('/api/patients/<patient_id>', methods=['GET'])
@token_required
def get_patient(current_user, patient_id):
    """Get patient by ID"""
    try:
        patient = db.patients.find_one({'_id': ObjectId(patient_id)}, {'password': 0})
    except:
        return jsonify({'success': False, 'message': 'Invalid patient ID'}), 400
    
    if not patient:
        return jsonify({'success': False, 'message': 'Patient not found'}), 404
    
    return jsonify({'success': True, 'patient': serialize_doc(patient)})


@app.route('/api/patients/<patient_id>', methods=['PUT'])
@token_required
def update_patient(current_user, patient_id):
    """Update patient info"""
    if current_user['type'] != 'patient' or current_user['id'] != patient_id:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    data = request.get_json()
    
    update_data = {'updated_at': datetime.utcnow()}
    
    allowed_fields = ['name', 'phone', 'governorate']
    for field in allowed_fields:
        if field in data:
            update_data[field] = data[field]
    
    if 'password' in data and data['password']:
        update_data['password'] = hash_password(data['password'])
    
    db.patients.update_one(
        {'_id': ObjectId(patient_id)},
        {'$set': update_data}
    )
    
    updated_patient = db.patients.find_one({'_id': ObjectId(patient_id)}, {'password': 0})
    
    return jsonify({
        'success': True,
        'message': 'تم تحديث البيانات بنجاح',
        'patient': serialize_doc(updated_patient)
    })


# ==================== Statistics Routes ====================

@app.route('/api/stats/doctor', methods=['GET'])
@token_required
def get_doctor_stats(current_user):
    """Get statistics for doctor dashboard"""
    if current_user['type'] != 'doctor':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    doctor = db.doctors.find_one({'_id': ObjectId(current_user['id'])})
    
    today = datetime.utcnow().strftime("%Y-%m-%d")
    
    # Get all bookings for this doctor
    all_bookings = list(db.bookings.find({
        'doctor_name': doctor['name'],
        'branch': doctor['branch']
    }))
    
    pending = [b for b in all_bookings if b['status'] == 'pending']
    completed = [b for b in all_bookings if b['status'] == 'completed']
    today_bookings = [b for b in all_bookings if b['date'] == today]
    
    return jsonify({
        'success': True,
        'stats': {
            'total': len(all_bookings),
            'pending': len(pending),
            'completed': len(completed),
            'today': len(today_bookings)
        }
    })


# ==================== Error Handlers ====================

# ==================== Chatbot Routes ====================

@app.route('/api/chatbot', methods=['POST'])
def chatbot():
    """AI-powered medical chatbot using Google Gemini"""
    data = request.get_json()
    user_message = data.get('message', '').strip()
    
    if not user_message:
        return jsonify({'success': False, 'message': 'الرسالة مطلوبة'}), 400
    
    # System prompt for medical context
    system_prompt = """أنت MedAssistant، مساعد طبي ذكي لعيادة SmartClinic. 
    أجب على الأسئلة الطبية العامة بشكل مختصر ومفيد باللغة العربية.
    
    معلومات عن العيادة:
    - لدينا ثلاثة فروع: القاهرة (شارع التحرير، الدقي)، الإسكندرية (شارع سعد زغلول)، المنصورة (شارع الجمهورية)
    - ساعات العمل: يومياً من 8 صباحاً حتى 10 مساءً
    - التخصصات: باطنة، أطفال، أسنان، جلدية
    - رقم التواصل: 0100 123 4567
    
    تنبيه: أنت لست طبيباً ولا تقدم تشخيصات طبية. انصح المستخدم دائماً بزيارة الطبيب للحالات الخطيرة.
    اجعل إجاباتك مختصرة (2-3 جمل) وودية."""
    
    
    if GEMINI_AVAILABLE:
        # Use Gemini AI
        client = genai.Client(api_key=app.config.get('GEMINI_API_KEY'))
        
        full_prompt = f"{system_prompt}\n\nسؤال المستخدم: {user_message}"
        
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=full_prompt
        )
        
        bot_response = response.text

    return jsonify({
        'success': True,
        'response': bot_response
    })
        
   



@app.errorhandler(404)
def not_found(error):
    return jsonify({'success': False, 'message': 'Resource not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'success': False, 'message': 'Internal server error'}), 500


# ==================== Main ====================

if __name__ == '__main__':
    print("=" * 50)
    print("SmartClinic Backend Server")
    print("=" * 50)
    print(f"Environment: {env}")
    print(f"Database: {app.config['DATABASE_NAME']}")
    print("=" * 50)
    
    app.run(host='0.0.0.0', port=5000, debug=True)
