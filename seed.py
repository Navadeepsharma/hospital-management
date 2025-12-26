from datetime import datetime, timedelta

from app import app                     
from application.models import *

with app.app_context():

    db.drop_all()
    db.create_all()


    cardio = Department(name="Cardiology", description="Specializes in the prevention, diagnosis, and treatment of heart and blood vessel conditions, including heart attacks, arrhythmias, and heart failure.")
    ortho = Department(name="Orthopedics", description="Provides diagnosis, treatment, and rehabilitation for bone, joint, muscle, and spine disorders, including fractures, arthritis, and sports injuries.")
    db.session.add_all([cardio, ortho])
    db.session.commit()

    
    u1 = User(fullname="John Doe", username="john123", email="john@mail.com", password="123", type="patient")
    u2 = User(fullname="Harvey Dent", username="harvey123", email="harvey@mail.com", password="123", type="patient")
    u3 = User(fullname="Dr. Meredith Grey", username="drgrey", email="grey@mail.com", password="123", type="doctor")
    u4 = User(fullname="Dr. Christina Yang", username="dryang", email="yang@mail.com", password="123", type="doctor")
    db.session.add_all([u1, u2, u3, u4])
    db.session.commit()

    
    d1 = Doctor(user_id=u3.id, department_id=cardio.id, experience=10, qualification="MBBS, MD (Cardiology)", description="Dr. Grey is expert in heart and vascular health, providing care for conditions like heart disease, hypertension, and arrhythmias, with a focus on prevention and treatment.")
    d2 = Doctor(user_id=u4.id, department_id=ortho.id, experience=7, qualification="MBBS, MD (Orthopedics), Phd(bone reconstruction)", description="Dr. Yang specializes in diagnosing and treating musculoskeletal conditions, including fractures, joint disorders, and sports injuries, ensuring patients regain mobility and strength.")
    db.session.add_all([d1, d2])
    db.session.commit()

    date1 = datetime.today() + timedelta(3)
    date1 = date1.date()
    a1 = DoctorAvailability(doctor_id=d1.id, date=date1, morning_available=True, evening_available=False )
    a2 = DoctorAvailability(doctor_id=d2.id, date=date1, morning_available=True, evening_available=True )
    db.session.add_all([a1, a2])
    db.session.commit()
    
    date2=datetime.today()
    date2=date2.date()
    ap1 = Appointment( patient_id=u1.id,  doctor_id=d1.id, date=date2, time="10:00-10:30am", status="booked")
    ap2 = Appointment( patient_id=u1.id,  doctor_id=d2.id, date=date2, time="8:00-8:30am", status="completed")
    ap3 = Appointment( patient_id=u2.id,  doctor_id=d2.id, date=date2, time="10:00-10:30am", status="booked")
    ap4 = Appointment( patient_id=u2.id,  doctor_id=d1.id, date=date2, time="8:00-8:30am", status="completed")
    db.session.add_all([ap1, ap2, ap3, ap4])
    db.session.commit()

    t1 = Treatment(patient_id=u1.id, doctor_id=d2.id, appointment_id=ap2.id,  visit_type="emergency", diagnosis="Fractured right wrist", tests_done="X-ray of right wrist", prescription="Physiotherapy for wrist mobility 3 times a week", medicine="buprofen 400 mg, 3 times daily; Calcium + Vitamin D supplements")
    t2 = Treatment(patient_id=u2.id, doctor_id=d1.id, appointment_id=ap4.id, visit_type="OPD", diagnosis="Hypertension",tests_done="ECG, Blood Pressure monitoring, Lipid profile", prescription="Follow a low-salt, low-fat diet and engage in moderate walking 20–30 minutes daily", medicine="Amlodipine 5 mg once daily; Aspirin 75 mg once daily")
    db.session.add_all([t1,t2])
    db.session.commit()

    print("Dummy data inserted successfully!")
