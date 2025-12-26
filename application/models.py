from .database import db
class User(db.Model):
  id = db.Column(db.Integer, primary_key=True)
  fullname = db.Column(db.String(), nullable=False) 
  username = db.Column(db.String(), unique=True, nullable=False)
  email=db.Column(db.String(), unique=True, nullable=False)
  password=db.Column(db.String(), nullable=False)
  type=db.Column(db.String(), nullable=False, default="patient")
  
  #relationships
  doctor = db.relationship("Doctor", backref="user", uselist=False)
  appointments = db.relationship("Appointment", backref="patient")
  treatments = db.relationship("Treatment", backref="patient")

class Doctor(db.Model):
  id = db.Column(db.Integer, primary_key = True)
  user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True )
  department_id = db.Column(db.Integer, db.ForeignKey("department.id"))
  experience= db.Column(db.Integer,nullable=False)
  qualification=db.Column(db.String(), nullable=False)
  description=db.Column(db.Text,nullable=False) 
 
  #relationships
  availability = db.relationship("DoctorAvailability", backref="doctor")
  appointments = db.relationship("Appointment", backref="doctor")
  treatments = db.relationship("Treatment", backref="doctor")


class Department(db.Model):
  id = db.Column(db.Integer, primary_key=True)
  name = db.Column(db.String, unique=True, nullable=False)
  description = db.Column(db.Text)
  
  #relationships
  doctors = db.relationship("Doctor", backref="department")
  
    
class DoctorAvailability(db.Model):
  id = db.Column(db.Integer, primary_key=True)
  doctor_id = db.Column(db.Integer, db.ForeignKey("doctor.id"))
  date = db.Column(db.Date, nullable=False)
  morning_available = db.Column(db.Boolean, default=False)
  evening_available = db.Column(db.Boolean, default=False)
    
class Appointment(db.Model):
  id = db.Column(db.Integer, primary_key=True)
  patient_id = db.Column(db.Integer, db.ForeignKey("user.id"))
  doctor_id = db.Column(db.Integer, db.ForeignKey("doctor.id"))
  date = db.Column(db.Date, nullable=False)
  time = db.Column(db.String(),nullable=False)
  status = db.Column(db.String(), default="booked") #booked->completed->canceld
  
  #relationship
  treatments = db.relationship("Treatment", backref="appointment")
    
class Treatment(db.Model):
  id = db.Column(db.Integer, primary_key=True)
  patient_id = db.Column(db.Integer, db.ForeignKey("user.id"))
  doctor_id = db.Column(db.Integer, db.ForeignKey("doctor.id"))
  appointment_id = db.Column(db.Integer, db.ForeignKey("appointment.id"))
  visit_type = db.Column(db.String(), nullable=False, default = "routine")  #"Routine", "Follow-up"
  tests_done = db.Column(db.Text, nullable=True)
  diagnosis = db.Column(db.Text, nullable=False)
  prescription = db.Column(db.Text, nullable=True)
  medicine = db.Column(db.Text, nullable=True)
  
    
class Blacklist(db.Model):
  id = db.Column(db.Integer, primary_key=True)
  fullname = db.Column(db.String(), nullable=False) 
  username = db.Column(db.String(), unique=True, nullable=False)
  email=db.Column(db.String(), unique=True, nullable=False)
  password=db.Column(db.String(), nullable=False)
  type=db.Column(db.String(), nullable=False)
  
