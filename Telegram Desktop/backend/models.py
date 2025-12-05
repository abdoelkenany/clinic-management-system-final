"""
MongoDB Models and Database Operations for SmartClinic
"""
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime
import hashlib

class Database:
    """Database connection and operations"""
    
    def __init__(self, uri, db_name):
        self.client = MongoClient(uri)
        self.db = self.client[db_name]
        
        # Collections
        self.doctors = self.db['doctors']
        self.patients = self.db['patients']
        self.bookings = self.db['bookings']
        self.branches = self.db['branches']
        self.specialties = self.db['specialties']
        
        # Create indexes
        self._create_indexes()
    
    def _create_indexes(self):
        """Create necessary indexes for better query performance"""
        self.doctors.create_index('email', unique=True)
        self.patients.create_index('email', unique=True)
        self.bookings.create_index([('doctor_id', 1), ('date', 1)])
        self.bookings.create_index('patient_id')
    
    def close(self):
        """Close database connection"""
        self.client.close()


# Helper function to hash passwords
def hash_password(password):
    """Simple password hashing using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password, hashed):
    """Verify password against hash"""
    return hash_password(password) == hashed


# Helper function to convert ObjectId to string
def serialize_doc(doc):
    """Convert MongoDB document to JSON-serializable dict"""
    if doc is None:
        return None
    
    doc = dict(doc)
    if '_id' in doc:
        doc['_id'] = str(doc['_id'])
    
    # Convert any nested ObjectIds
    for key, value in doc.items():
        if isinstance(value, ObjectId):
            doc[key] = str(value)
        elif isinstance(value, datetime):
            doc[key] = value.isoformat()
        elif isinstance(value, list):
            doc[key] = [serialize_doc(item) if isinstance(item, dict) else str(item) if isinstance(item, ObjectId) else item for item in value]
        elif isinstance(value, dict):
            doc[key] = serialize_doc(value)
    
    return doc


"""
MongoDB Schema Definitions (for reference):

1. doctors collection:
{
    "_id": ObjectId,
    "name": "د. أحمد محمود",
    "email": "ahmed.mahmoud@smartclinic.com",
    "password": "hashed_password",
    "specialty": "باطنة",
    "branch": "القاهرة",
    "price": 300,
    "phone": "01234567890",
    "image": "👨‍⚕️",
    "available": true,
    "working_hours": {
        "start": "09:00",
        "end": "18:00"
    },
    "created_at": datetime,
    "updated_at": datetime
}

2. patients collection:
{
    "_id": ObjectId,
    "name": "محمد أحمد",
    "email": "patient@test.com",
    "password": "hashed_password",
    "phone": "01234567890",
    "birth_date": "1990-01-01",
    "gender": "ذكر",
    "governorate": "القاهرة",
    "status": "active",
    "created_at": datetime,
    "updated_at": datetime
}

3. bookings collection:
{
    "_id": ObjectId,
    "patient_id": ObjectId,
    "patient_name": "محمد أحمد",
    "patient_email": "patient@test.com",
    "patient_phone": "01234567890",
    "doctor_id": ObjectId,
    "doctor_name": "د. أحمد محمود",
    "branch": "القاهرة",
    "specialty": "باطنة",
    "price": 300,
    "date": "2025-12-01",
    "time": "10:00 صباحًا",
    "payment_method": "نقداً في العيادة",
    "payment_status": "غير مدفوع",
    "status": "pending", // pending, completed, cancelled
    "medical_report": {
        "diagnosis": "...",
        "tests": ["صورة دم كاملة", "تحليل بول"],
        "prescription": "...",
        "notes": "...",
        "report_date": datetime
    },
    "created_at": datetime,
    "updated_at": datetime
}

4. branches collection:
{
    "_id": ObjectId,
    "name": "القاهرة",
    "name_en": "cairo",
    "address": "123 شارع التحرير، الدقي، القاهرة",
    "phone": "02 2345 6789",
    "working_hours": "يومياً من 8 صباحاً حتى 10 مساءً",
    "specialties": ["باطنة", "أطفال", "أسنان", "جلدية"],
    "active": true
}

5. specialties collection:
{
    "_id": ObjectId,
    "name": "باطنة",
    "name_en": "internal",
    "description": "تشخيص وعلاج الأمراض الداخلية",
    "icon": "bi-heart-pulse",
    "active": true
}
"""
