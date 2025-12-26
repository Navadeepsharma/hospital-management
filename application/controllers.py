from flask import Flask, redirect, render_template, request
from flask import current_app as app
from .models import *
from datetime import datetime, timedelta
from sqlalchemy import or_

@app.route("/")
def index():
    return redirect("/login")

@app.route("/login",methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        pwd = request.form.get("pwd")
        this_user = User.query.filter_by(username=username).first()
        
        if this_user:
            if this_user.password == pwd:
                if this_user.type == "admin":
                    return redirect("/admin")
                elif this_user.type == "patient":
                    return redirect(f"/home/{this_user.id}")
                else:
                    return redirect(f"/doctor/{this_user.id}")
            else:
                return render_template("incorrect_password.html")
        else:
            return render_template("nouserexist.html")
                
    return render_template("login.html")

@app.route("/register",methods=["GET","POST"])
def register():
    if request.method == "POST":
        fname = request.form.get("fname")
        username = request.form.get("username")
        email = request.form.get("email")
        pwd = request.form.get("pwd")
        user_name = User.query.filter_by(username=username).first()
        user_email = User.query.filter_by(email=email).first()
        if user_email or user_name:
            if user_email and user_name:
                return render_template("alreadyexists.html")
            elif user_email:
                return render_template("emailexists.html")
            elif user_name:
                return render_template("usernameexists.html")
        else:
            new_user = User(fullname = fname, username = username, email = email, password = pwd)
            db.session.add(new_user)
            db.session.commit()
            return redirect("/login") 
    return render_template("register.html")

@app.route("/admin")
def adimn():
    this_user = User.query.filter_by(type="admin").first()
    all_doctor = User.query.filter_by(type="doctor").all()
    all_patient = User.query.filter_by(type="patient").all()
    all_department = Department.query.all()
    all_appointments = Appointment.query.all()
    return render_template("admin_Dash.html",this_user = this_user, all_doctor = all_doctor, all_patient=all_patient, all_department = all_department, all_appointments=all_appointments)

@app.route("/registerdoc", methods=["GET","POST"])
def registerdoc():
    if request.method == "POST":
        fname = request.form.get("fname")
        username = request.form.get("username")
        email = request.form.get("email")
        pwd = request.form.get("pwd")
        dpt= request.form.get("dpt").strip()
        quali  = request.form.get("quali")
        exp = request.form.get("exp")
        desc = request.form.get("desc")
        user_name = User.query.filter_by(username=username).first()
        user_email = User.query.filter_by(email=email).first()
        if user_email or user_name:
            if user_email and user_name:
                return render_template("alreadyexists.html")
            elif user_email:
                return render_template("emailexists.html")
            elif user_name:
                return render_template("usernameexists.html")
        else:
            depart=Department.query.filter_by(name=dpt).first()
            if not depart:
                depart = Department(name=dpt)
                db.session.add(depart)
                db.session.commit()
            new_user = User(fullname = fname, username = username, email = email, password = pwd, type = "doctor" )
            db.session.add(new_user)
            db.session.commit()
            new_doctor = Doctor(user_id = new_user.id, department_id = depart.id, experience = exp, qualification = quali, description = desc)
            db.session.add(new_doctor)
            db.session.commit()
            return redirect("/admin") 
    return render_template("new_doctor.html")

@app.route("/edit/doc/<int:user_id>", methods=["GET","POST"])
def editdoc(user_id):
    user=User.query.filter_by(id=user_id).first()
    doc=Doctor.query.filter_by(user_id=user_id).first()
    if request.method=="POST":
        fname = request.form.get("fname")
        pwd = request.form.get("pwd")
        dpt= request.form.get("dpt")
        quali  = request.form.get("quali")
        exp = request.form.get("exp")
        desc = request.form.get("desc")
        user.fullname= fname
        user.password =pwd 
        depart=Department.query.filter_by(name=dpt).first()
        if not depart:
            depart = Department(name=dpt)
            db.session.add(depart)
            db.session.commit()
        doc.department_id = depart.id
        doc.qualification = quali
        doc.experience = exp
        doc.description = desc
        db.session.commit()
        return redirect("/admin")
    return render_template("edit_doctor.html",doc=doc,user=user, act=f"/edit/doc/{user.id}")

@app.route("/blacklist/<int:user_id>")
def blacklistuser(user_id):
    user = User.query.filter_by(id=user_id).first()
    blacklist_user = Blacklist(id=user.id, fullname = user.fullname, username = user.username, email = user.email, password = user.password, type = user.type )
    db.session.add(blacklist_user)
    if user.type=="doctor":
        doc=Doctor.query.filter_by(user_id=user.id).first()
        db.session.delete(doc)
        db.session.commit()
    db.session.delete(user)
    db.session.commit()
    return redirect("/admin")

@app.route("/delete/<int:user_id>")
def deleteuser(user_id):
    user = User.query.filter_by(id=user_id).first()
    if user.type=="doctor":
        doc=Doctor.query.filter_by(user_id=user.id).first()
        db.session.delete(doc)
        db.session.commit()
    db.session.delete(user)
    db.session.commit()
    return redirect("/admin")

@app.route("/edit/patient/<int:user_id>", methods=["GET","POST"])
def editpatient(user_id):
    user=User.query.filter_by(id=user_id).first()
    if request.method=="POST":
        fname = request.form.get("fname")
        pwd = request.form.get("pwd")
        user.fullname= fname
        user.password =pwd 
        db.session.commit()
        return redirect("/admin")
    return render_template("edit_patient.html",user=user, act=f"/edit/patient/{user.id}")

@app.route("/admin/viewpatientdetails/<int:user_id>")
def adminviewpatienthist(user_id):
    this_user=User.query.filter_by(id=user_id).first()
    treatments=Treatment.query.filter_by(id=this_user.id).all()
    return render_template("patient_hist.html",this_user=this_user,treatments=treatments, back ="/admin" )

@app.route("/admin/department/<int:id>")
def viewdepart(id):
    dept=Department.query.filter_by(id=id).first()
    doctors=Doctor.query.filter_by(department_id = dept.id).all()
    return render_template("dept_details.html",dept=dept,doctors=doctors, back="/admin", docdetail=f"/admin/docdetails/")

@app.route("/admin/docdetails/<int:docuser_id>")
def adminviewdoc(docuser_id):
    doc=Doctor.query.filter_by(user_id=docuser_id).first()
    return render_template("doc_details.html", doc=doc,back=f"/admin/department/{doc.department_id}",availability = f"/admin/docdetails/{docuser_id}/availability")        

@app.route("/admin/docdetails/<int:docuser_id>/availability")
def adimnviewavailability(docuser_id):
    doc=Doctor.query.filter_by(user_id=docuser_id).first()
    days = []
    today = datetime.today()
    for i in range(1, 8):
        date = today + timedelta(days=i)
        days.append(date.date())
    records = DoctorAvailability.query.filter(DoctorAvailability.doctor_id == doc.id, DoctorAvailability.date.in_(days)).all()
    return render_template("check_availability.html",doc=doc, records =records, back=f"/admin/docdetails/{docuser_id}", type="admin")

@app.route("/newdepartment", methods=["GET","POST"])
def registerdept():
    if request.method == "POST":
        name = request.form.get("name")
        desc = request.form.get("desc")
        dpt = Department.query.filter_by(name=name).first()
        if dpt:
                return "<h1>Department already exists</h1>"       
        else:
            new_dpt = Department(name = name, description=desc )
            db.session.add(new_dpt)
            db.session.commit()
            return redirect("/admin") 
    return render_template("newdept.html")

@app.route("/edit/department/<int:department_id>", methods=["GET","POST"])
def editpdepartment(department_id):
    dpt=Department.query.filter_by(id=department_id).first()
    if request.method=="POST":
        name = request.form.get("name")
        desc = request.form.get("desc")
        dpt.name= name
        dpt.description=desc 
        db.session.commit()
        return redirect("/admin")
    return render_template("editdepartment.html",dpt=dpt)

@app.route("/home/<int:user_id>")
def patientdash(user_id):
    this_user = User.query.filter_by(id=user_id).first()
    all_department = Department.query.all()
    appointments=Appointment.query.filter_by(patient_id=this_user.id,status="booked").all()
    return render_template("patient_dash.html",this_user=this_user,all_department=all_department, appointments=appointments)

@app.route("/home/<int:user_id>/edit", methods=["GET","POST"])
def homeeditprofile(user_id):
    user=User.query.filter_by(id=user_id).first()
    if request.method=="POST":
        fname = request.form.get("fname")
        pwd = request.form.get("pwd")
        user.fullname= fname
        user.password =pwd 
        db.session.commit()
        return redirect(f"/home/{user.id}")
    return render_template("edit_patient.html",user=user, act = f"/home/{user_id}/edit")

@app.route("/patient/<int:patient_id>/department/<int:department_id>")
def viewdepartpatient(patient_id,department_id):
    dept=Department.query.filter_by(id=department_id).first()
    doctors=Doctor.query.filter_by(department_id = dept.id).all()
    
    return render_template("dept_details.html",dept=dept,doctors=doctors, docdetail=f"/patient/{patient_id}/docdetails/",back=f"/home/{patient_id}")  

@app.route("/patient/<int:patient_id>/docdetails/<int:docuser_id>")
def viewdoc(patient_id,docuser_id):
    doc=Doctor.query.filter_by(user_id=docuser_id).first()
    return render_template("doc_details.html", doc=doc,availability = f"/patient/{patient_id}/docdetails/{docuser_id}/availability", back=f"/patient/{patient_id}/department/{doc.department_id}")

@app.route("/patient/<int:patient_id>/docdetails/<int:docuser_id>/availability")
def patientviewavailability(patient_id, docuser_id ):
    doc=Doctor.query.filter_by(user_id=docuser_id).first()
    days = []
    today = datetime.today()
    for i in range(1, 8):
        date = today + timedelta(days=i)
        days.append(date.date())
    records = DoctorAvailability.query.filter(DoctorAvailability.doctor_id == doc.id, DoctorAvailability.date.in_(days)).all()
    return render_template("check_availability.html", patient_id=patient_id, doc=doc, records =records, back=f"/patient/{patient_id}/docdetails/{docuser_id}",type="patient")

@app.route("/patient/<int:patient_id>/docdetails/<int:docuser_id>/book", methods=["GET","POST"])
def booking(patient_id,docuser_id):
    doc=Doctor.query.filter_by(user_id=docuser_id).first()
    days = []
    today = datetime.today()
    for i in range(1, 8):
        date = today + timedelta(days=i)
        days.append(date.date())
    if request.method =="POST":
        date = request.form.get("date")
        time = request.form.get("time")
        date = datetime.strptime(date, "%Y-%m-%d").date()
        morning_slot = ["8:00-8:30am", "8:30-9:00am", "9:00-9:30am", "9:30-10:00am", "10:00-10:30am", "10:30-11:00am"]
        evening_slot = ["4:00-4:30pm", "4:30-5:00pm", "5:00-5:30pm", "5:30-6:00pm", "6:00-6:30pm", "6:30-7:00pm"]
        availability = DoctorAvailability.query.filter_by(doctor_id = doc.id, date=date).first()
        apt = Appointment.query.filter_by(doctor_id = doc.id, date = date ,time = time).first()
        if not availability:
            return "<h1>Sorry! Doctor has not set availability for this day.</h1>"
        if time in morning_slot:
            if not availability.morning_available:
                return "<h1>Doctor is not available </h1>"
            else:
                if apt and apt.status == "booked":
                    return "<h1>Sorry time slot is booked by other patient</h1>"
                else:
                    new_record = Appointment(patient_id = patient_id, doctor_id = doc.id, date=date, time=time, status = "booked")
                    db.session.add(new_record)
                    db.session.commit()
                    return redirect(f"/home/{patient_id}")
        else:
            if not availability.evening_available:
                return "<h1>Doctor is not available </h1>"
            else:
                if apt and apt.status == "booked":
                    return "<h1>Sorry time slot is booked by other patient</h1>"
                else:
                    new_record = Appointment(patient_id = patient_id, doctor_id = doc.id, date=date, time=time, status = "booked")
                    db.session.add(new_record)
                    db.session.commit()
                    return redirect(f"/home/{patient_id}")
    return render_template("book_doctor.html", doc=doc,patient_id=patient_id, days=days )

@app.route("/patient/history/<int:user_id>")
def patienthist(user_id):
    this_user=User.query.filter_by(id=user_id).first()
    treatments=Treatment.query.filter_by(patient_id=this_user.id).all()
    return render_template("patient_hist.html",this_user=this_user,treatments=treatments, back =f"/home/{user_id}" )

@app.route("/cancel/<int:patient_id>/<int:appointment_id>")
def cancelappointment(patient_id, appointment_id):
    apt=Appointment.query.filter_by(id=appointment_id).first()
    apt.status="canceled"
    db.session.commit()
    return redirect(f"/home/{patient_id}")

@app.route("/doctor/<int:user_id>")
def doctordash(user_id):
    this_user=User.query.filter_by(id=user_id).first()
    doc = Doctor.query.filter_by(user_id=this_user.id).first()
    appointments=Appointment.query.filter_by(doctor_id = doc.id, status="booked").all()
    patient_ids = [a.patient_id for a in appointments]
    treatments = Treatment.query.filter(or_(Treatment.doctor_id == doc.id,Treatment.patient_id.in_(patient_ids))).distinct(Treatment.patient_id).all()
    return render_template("doctor_dash.html",this_user=this_user,appointments = appointments, treatments = treatments)

@app.route("/doc/<int:docuser_id>/cancel/<int:appointment_id>")
def doccancelappointment(docuser_id, appointment_id):
    apt=Appointment.query.filter_by(id=appointment_id).first()
    apt.status="canceled"
    db.session.commit()
    return redirect(f"/doctor/{docuser_id}")

@app.route("/doc/<int:docuser_id>/complete/<int:appointment_id>")
def doccompleteappointment(docuser_id, appointment_id):
    apt=Appointment.query.filter_by(id=appointment_id).first()
    apt.status="completed"
    db.session.commit()
    return redirect(f"/doctor/{docuser_id}")

@app.route("/update/patienthist/<int:appointment_id>", methods=["GET","POST"])
def updatepatienthist(appointment_id):
    apt = Appointment.query.filter_by(id=appointment_id).first()
    if request.method=="POST":
        visittype = request.form.get("visittype")
        testdone = request.form.get("testdone")
        diagnosis = request.form.get("diagnosis")
        medicines = request.form.get("medicines")
        prescription = request.form.get("prescription")
        trt = Treatment.query.filter_by(appointment_id = apt.id).first()
        if trt:
            trt.visit_type = visittype
            trt.tests_done = testdone
            trt.diagnosis = diagnosis
            trt.prescription =prescription
            trt.medicine = medicines
            db.session.commit()
        else:
            trt = Treatment(patient_id = apt.patient_id, doctor_id = apt.doctor_id,appointment_id = apt.id, visit_type = visittype, tests_done = testdone, diagnosis = diagnosis, prescription =prescription, medicine = medicines)
            db.session.add(trt)
            db.session.commit()
        return redirect(f"/doctor/{apt.doctor.user.id}")
    return render_template("update_patient_hist.html",apt=apt)

@app.route("/<int:viewer_id>/doctor/<int:doctoruser_id>/patient/history/<int:user_id>")
def docpatienthist(user_id,doctoruser_id,viewer_id):
    this_user=User.query.filter_by(id=user_id).first()
    treatments=Treatment.query.filter_by(patient_id=this_user.id).all()
    return render_template("patient_hist.html",this_user=this_user,treatments=treatments, back =f"/doctor/{viewer_id}" )

@app.route("/doctor/edit/<int:user_id>", methods=["GET","POST"])
def doceditprofile(user_id):
    user=User.query.filter_by(id=user_id).first()
    doc=Doctor.query.filter_by(user_id=user_id).first()
    if request.method=="POST":
        fname = request.form.get("fname")
        pwd = request.form.get("pwd")
        dpt= request.form.get("dpt")
        quali  = request.form.get("quali")
        exp = request.form.get("exp")
        desc = request.form.get("desc")
        user.fullname= fname
        user.password =pwd 
        depart=Department.query.filter_by(name=dpt).first()
        if not depart:
            depart = Department(name=dpt)
            db.session.add(depart)
            db.session.commit()
        doc.department_id = depart.id
        doc.qualification = quali
        doc.experience = exp
        doc.description = desc
        db.session.commit()
        return redirect(f"/doctor/{user.id}")
    return render_template("edit_doctor.html",doc=doc,user=user, act=f"/doctor/edit/{user.id}")

@app.route("/doctor/<int:user_id>/provideavailability", methods=["GET", "POST"])
def provideavailability(user_id):
    doc = Doctor.query.filter_by(user_id = user_id).first()
    days=[]
    today=datetime.today()
    for i in range(1,8):
        date = today + timedelta(days=i)
        days.append(date.date())
    if request.method=="POST":
        for d in days:
            
            morning = bool(int(request.form.get(f"morning_{d}")))
            evening = bool(int(request.form.get(f"evening_{d}")))
            record = DoctorAvailability.query.filter_by(doctor_id=doc.id, date=d ).first()
            if record:
                record.morning_available = morning
                record.evening_available = evening
                db.session.commit()
            else:
                new_record= DoctorAvailability(doctor_id = doc.id, date = d, morning_available =morning, evening_available = evening)
                db.session.add(new_record)
                db.session.commit()
        return redirect(f"/doctor/{user_id}")
    return render_template("doc_availability.html", days = days,user_id=user_id, back=f"/doctor/{user_id}")

@app.route("/admin/search")
def search():
    search_word = request.args.get("search")
    key1 = request.args.get("key1")
    key2 = request.args.get("key2")
    result = []
    if key1 == "Doctor":
        if key2 =="name":
            result = User.query.filter_by(fullname = search_word, type="doctor").all()
        elif key2 =="id":
            result = User.query.filter_by(id = search_word, type="doctor").all()
        elif key2 == "email":
            result = User.query.filter_by(email = search_word, type="doctor").all()
        elif key2 == "username":
            result = User.query.filter_by(username = search_word, type="doctor").all()
        elif key2== "department":
            dept = Department.query.filter_by(name = search_word).first()
            doc = Doctor.query.filter_by(department_id = dept.id).all()
            user_ids = [d.user_id for d in doc]
            result = User.query.filter(User.id.in_(user_ids)).all()
        else:
            return "<h1>Please Select Suitable Key</h1>"
    else:
        if key2 =="name":
            result = User.query.filter_by(fullname = search_word, type="patient").all()
        elif key2 =="id":
            result = User.query.filter_by(id = search_word, type="patient").all()
        elif key2 == "email":
            result = User.query.filter_by(email = search_word, type="patient").all()
        elif key2 == "username":
            result = User.query.filter_by(username = search_word, type="patient").all()
        else:
            return "<h1>Please Select Suitable Key</h1>"
    return render_template("adminsearchresult.html",result=result,key1=key1)

@app.route("/home/<int:user_id>/search")
def patientsearch(user_id):
    search_word = request.args.get("search")
    key1 = request.args.get("key1")
    
    result = []
    
    if key1 =="name":
        result = User.query.filter_by(fullname = search_word, type="doctor").all()
    elif key1 == "department":
        dept = Department.query.filter_by(name = search_word).first()
        doc = Doctor.query.filter_by(department_id = dept.id).all()
        user_ids = [d.user_id for d in doc]
        result = User.query.filter(User.id.in_(user_ids)).all()
    else:
        return "<h1>Please Select Key</h1>"
    
    return render_template("patientsearchresult.html",result=result, patient_id = user_id)