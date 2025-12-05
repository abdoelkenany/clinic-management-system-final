"""
Seed script to populate MongoDB with initial data
"""
from pymongo import MongoClient
from datetime import datetime
from models import hash_password

# MongoDB connection
MONGODB_URI = 'mongodb://127.0.0.1:27017/'
DATABASE_NAME = 'smartclinic_db'

def seed_database():
    """Populate database with initial data"""
    client = MongoClient(MONGODB_URI)
    db = client[DATABASE_NAME]
    
    # Clear existing data
    db.doctors.delete_many({})
    db.patients.delete_many({})
    db.branches.delete_many({})
    db.specialties.delete_many({})
    db.bookings.delete_many({})
    
    print("Cleared existing data...")
    
    # Seed Branches
    branches = [
        {
            "name": "القاهرة",
            "name_en": "cairo",
            "address": "123 شارع التحرير، الدقي، القاهرة",
            "phone": "02 2345 6789",
            "working_hours": "يومياً من 8 صباحاً حتى 10 مساءً",
            "specialties": ["باطنة", "أطفال", "أسنان", "جلدية"],
            "active": True,
            "created_at": datetime.utcnow()
        },
        {
            "name": "الإسكندرية",
            "name_en": "alexandria",
            "address": "45 شارع سعد زغلول، محطة الرمل، الإسكندرية",
            "phone": "03 4567 8901",
            "working_hours": "يومياً من 8 صباحاً حتى 10 مساءً",
            "specialties": ["باطنة", "أطفال", "أسنان"],
            "active": True,
            "created_at": datetime.utcnow()
        },
        {
            "name": "المنصورة",
            "name_en": "mansoura",
            "address": "78 شارع الجمهورية، حي الجامعة، المنصورة",
            "phone": "050 2345 678",
            "working_hours": "يومياً من 8 صباحاً حتى 10 مساءً",
            "specialties": ["باطنة", "أطفال", "أسنان"],
            "active": True,
            "created_at": datetime.utcnow()
        }
    ]
    
    db.branches.insert_many(branches)
    print(f"Inserted {len(branches)} branches")
    
    # Seed Specialties
    specialties = [
        {
            "name": "باطنة",
            "name_en": "internal",
            "description": "تشخيص وعلاج الأمراض الداخلية للبالغين",
            "icon": "bi-heart-pulse",
            "active": True,
            "created_at": datetime.utcnow()
        },
        {
            "name": "أطفال",
            "name_en": "pediatrics",
            "description": "رعاية طبية شاملة للأطفال",
            "icon": "bi-emoji-smile",
            "active": True,
            "created_at": datetime.utcnow()
        },
        {
            "name": "أسنان",
            "name_en": "dental",
            "description": "علاج وتجميل الأسنان",
            "icon": "bi-emoji-laughing",
            "active": True,
            "created_at": datetime.utcnow()
        },
        {
            "name": "جلدية",
            "name_en": "dermatology",
            "description": "علاج أمراض الجلد والتجميل",
            "icon": "bi-person-badge",
            "active": True,
            "created_at": datetime.utcnow()
        }
    ]
    
    db.specialties.insert_many(specialties)
    print(f"Inserted {len(specialties)} specialties")
    
    # Seed Doctors
    doctors = [
        # Cairo doctors
        {
            "name": "د. أحمد محمود",
            "email": "ahmed.mahmoud@smartclinic.com",
            "password": hash_password("123456"),
            "specialty": "باطنة",
            "branch": "القاهرة",
            "price": 300,
            "phone": "01000000001",
            "image": "👨‍⚕️",
            "available": True,
            "working_hours": {"start": "09:00", "end": "18:00"},
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "د. ليلى عبد الرحمن",
            "email": "layla.abdelrahman@smartclinic.com",
            "password": hash_password("123456"),
            "specialty": "باطنة",
            "branch": "القاهرة",
            "price": 350,
            "phone": "01000000002",
            "image": "👩‍⚕️",
            "available": True,
            "working_hours": {"start": "10:00", "end": "19:00"},
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "د. سارة إبراهيم",
            "email": "sara.ibrahim@smartclinic.com",
            "password": hash_password("123456"),
            "specialty": "أطفال",
            "branch": "القاهرة",
            "price": 250,
            "phone": "01000000003",
            "image": "👩‍⚕️",
            "available": True,
            "working_hours": {"start": "09:00", "end": "17:00"},
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "د. خالد مصطفى",
            "email": "khaled.mostafa@smartclinic.com",
            "password": hash_password("123456"),
            "specialty": "أطفال",
            "branch": "القاهرة",
            "price": 280,
            "phone": "01000000004",
            "image": "👨‍⚕️",
            "available": True,
            "working_hours": {"start": "11:00", "end": "20:00"},
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "د. ريم عماد",
            "email": "reem.emad@smartclinic.com",
            "password": hash_password("123456"),
            "specialty": "أسنان",
            "branch": "القاهرة",
            "price": 400,
            "phone": "01000000005",
            "image": "👩‍⚕️",
            "available": True,
            "working_hours": {"start": "09:00", "end": "18:00"},
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "د. وليد سعيد",
            "email": "waleed.saeed@smartclinic.com",
            "password": hash_password("123456"),
            "specialty": "أسنان",
            "branch": "القاهرة",
            "price": 450,
            "phone": "01000000006",
            "image": "👨‍⚕️",
            "available": True,
            "working_hours": {"start": "10:00", "end": "19:00"},
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "د. نادية كمال",
            "email": "nadia.kamal@smartclinic.com",
            "password": hash_password("123456"),
            "specialty": "جلدية",
            "branch": "القاهرة",
            "price": 320,
            "phone": "01000000007",
            "image": "👩‍⚕️",
            "available": True,
            "working_hours": {"start": "09:00", "end": "17:00"},
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        # Alexandria doctors
        {
            "name": "د. سامي يوسف",
            "email": "sami.youssef@smartclinic.com",
            "password": hash_password("123456"),
            "specialty": "باطنة",
            "branch": "الإسكندرية",
            "price": 280,
            "phone": "01000000008",
            "image": "👨‍⚕️",
            "available": True,
            "working_hours": {"start": "09:00", "end": "18:00"},
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "د. هبة الله",
            "email": "heba.allah@smartclinic.com",
            "password": hash_password("123456"),
            "specialty": "باطنة",
            "branch": "الإسكندرية",
            "price": 300,
            "phone": "01000000009",
            "image": "👩‍⚕️",
            "available": True,
            "working_hours": {"start": "10:00", "end": "19:00"},
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "د. منى حسام",
            "email": "mona.hossam@smartclinic.com",
            "password": hash_password("123456"),
            "specialty": "أطفال",
            "branch": "الإسكندرية",
            "price": 240,
            "phone": "01000000010",
            "image": "👩‍⚕️",
            "available": True,
            "working_hours": {"start": "09:00", "end": "17:00"},
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "د. هشام فوزي",
            "email": "hesham.fawzy@smartclinic.com",
            "password": hash_password("123456"),
            "specialty": "أسنان",
            "branch": "الإسكندرية",
            "price": 380,
            "phone": "01000000011",
            "image": "👨‍⚕️",
            "available": True,
            "working_hours": {"start": "09:00", "end": "18:00"},
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "د. يوسف حمدي",
            "email": "youssef.hamdy@smartclinic.com",
            "password": hash_password("123456"),
            "specialty": "أسنان",
            "branch": "الإسكندرية",
            "price": 420,
            "phone": "01000000012",
            "image": "👨‍⚕️",
            "available": True,
            "working_hours": {"start": "10:00", "end": "19:00"},
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        # Mansoura doctors
        {
            "name": "د. ياسر عبد الله",
            "email": "yasser.abdullah@smartclinic.com",
            "password": hash_password("123456"),
            "specialty": "باطنة",
            "branch": "المنصورة",
            "price": 270,
            "phone": "01000000013",
            "image": "👨‍⚕️",
            "available": True,
            "working_hours": {"start": "09:00", "end": "18:00"},
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "د. سمر إبراهيم",
            "email": "samar.ibrahim@smartclinic.com",
            "password": hash_password("123456"),
            "specialty": "أطفال",
            "branch": "المنصورة",
            "price": 230,
            "phone": "01000000014",
            "image": "👩‍⚕️",
            "available": True,
            "working_hours": {"start": "09:00", "end": "17:00"},
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "د. محمد علي",
            "email": "mohamed.ali@smartclinic.com",
            "password": hash_password("123456"),
            "specialty": "أطفال",
            "branch": "المنصورة",
            "price": 250,
            "phone": "01000000015",
            "image": "👨‍⚕️",
            "available": True,
            "working_hours": {"start": "10:00", "end": "19:00"},
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "د. كريم حمدي",
            "email": "kareem.hamdy@smartclinic.com",
            "password": hash_password("123456"),
            "specialty": "أسنان",
            "branch": "المنصورة",
            "price": 370,
            "phone": "01000000016",
            "image": "👨‍⚕️",
            "available": True,
            "working_hours": {"start": "09:00", "end": "18:00"},
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
    ]
    
    db.doctors.insert_many(doctors)
    print(f"Inserted {len(doctors)} doctors")
    
    # Seed Patients
    patients = [
        {
            "name": "محمد أحمد",
            "email": "patient@test.com",
            "password": hash_password("123456"),
            "phone": "01234567890",
            "birth_date": "1990-01-01",
            "gender": "ذكر",
            "governorate": "القاهرة",
            "status": "active",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "فاطمة محمود",
            "email": "fatma@test.com",
            "password": hash_password("123456"),
            "phone": "01234567891",
            "birth_date": "1985-05-15",
            "gender": "أنثى",
            "governorate": "الإسكندرية",
            "status": "active",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "علي حسن",
            "email": "ali@test.com",
            "password": hash_password("123456"),
            "phone": "01234567892",
            "birth_date": "1992-08-20",
            "gender": "ذكر",
            "governorate": "المنصورة",
            "status": "active",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
    ]
    
    db.patients.insert_many(patients)
    print(f"Inserted {len(patients)} patients")
    
    # Get doctor and patient IDs for sample bookings
    ahmed_doctor = db.doctors.find_one({"name": "د. أحمد محمود"})
    patient1 = db.patients.find_one({"email": "patient@test.com"})
    patient2 = db.patients.find_one({"email": "fatma@test.com"})
    
    # Seed Sample Bookings
    today = datetime.utcnow().strftime("%Y-%m-%d")
    bookings = [
        {
            "patient_id": patient1["_id"],
            "patient_name": patient1["name"],
            "patient_email": patient1["email"],
            "patient_phone": patient1["phone"],
            "doctor_id": ahmed_doctor["_id"],
            "doctor_name": ahmed_doctor["name"],
            "branch": "القاهرة",
            "specialty": "باطنة",
            "price": 300,
            "date": today,
            "time": "10:00 صباحًا",
            "payment_method": "نقداً في العيادة",
            "payment_status": "غير مدفوع",
            "status": "pending",
            "medical_report": None,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "patient_id": patient2["_id"],
            "patient_name": patient2["name"],
            "patient_email": patient2["email"],
            "patient_phone": patient2["phone"],
            "doctor_id": ahmed_doctor["_id"],
            "doctor_name": ahmed_doctor["name"],
            "branch": "القاهرة",
            "specialty": "باطنة",
            "price": 300,
            "date": today,
            "time": "11:00 صباحًا",
            "payment_method": "بطاقة ائتمان",
            "payment_status": "مدفوع",
            "status": "pending",
            "medical_report": None,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
    ]
    
    db.bookings.insert_many(bookings)
    print(f"Inserted {len(bookings)} sample bookings")
    
    client.close()
    print("\n✅ Database seeded successfully!")
    print("\nTest credentials:")
    print("Patient: patient@test.com / 123456")
    print("Doctor: د. أحمد محمود / 123456")


if __name__ == "__main__":
    seed_database()
