from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import pandas as pd
import os

app = Flask(__name__)

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///school.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = "school_app_secret_key"

db = SQLAlchemy(app)

# Database Model
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    grade = db.Column(db.String(50), nullable=False)
    dob = db.Column(db.Date, nullable=False)

# Create Database
with app.app_context():
    db.create_all()

# Age Calculation Utility
def calculate_age(dob, ref_date_str):
    try:
        target_date = datetime.strptime(ref_date_str, '%d.%m.%Y').date()
        age = target_date.year - dob.year - ((target_date.month, target_date.day) < (dob.month, dob.day))
        return age
    except:
        return 0

# --- ROUTES ---

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        name = request.form.get('name')
        grade = request.form.get('grade')
        dob_str = request.form.get('dob')
        
        if name and grade and dob_str:
            dob = datetime.strptime(dob_str, '%Y-%m-%d').date()
            new_student = Student(name=name, grade=grade, dob=dob)
            db.session.add(new_student)
            db.session.commit()
            flash("စာရင်းသွင်းခြင်း အောင်မြင်ပါသည်။")
        return redirect(url_for('index'))
        
    students = Student.query.all()
    return render_template('index.html', students=students)

@app.route('/import', methods=['POST'])
def import_excel():
    file = request.files.get('file')
    if file:
        df = pd.read_excel(file)
        for _, row in df.iterrows():
            # Excel ထဲက Column name တွေက name, grade, dob ဖြစ်ရပါမယ်
            new_student = Student(
                name=row['name'],
                grade=str(row['grade']),
                dob=pd.to_datetime(row['dob']).date()
            )
            db.session.add(new_student)
        db.session.commit()
        flash("Excel Import အောင်မြင်ပါသည်။")
    return redirect(url_for('index'))

@app.route('/delete_all', methods=['POST'])
def delete_all():
    db.session.query(Student).delete()
    db.session.commit()
    flash("ဒေတာအားလုံးကို ဖျက်ပြီးပါပြီ။")
    return redirect(url_for('index'))

@app.route('/ages', methods=['GET', 'POST'])
def ages_summary():
    ref_date = request.form.get('ref_date', '01.06.2026')
    students = Student.query.all()
    
    age_counts = {}
    for s in students:
        age = calculate_age(s.dob, ref_date)
        if 5 <= age <= 18:
            age_counts[age] = age_counts.get(age, 0) + 1
            
    sorted_ages = dict(sorted(age_counts.items()))
    return render_template('ages.html', age_summary=sorted_ages, ref_date=ref_date)

@app.route('/details')
def age_details():
    ref_date = "01.06.2026"
    students = Student.query.all()
    
    details = {}
    for s in students:
        age = calculate_age(s.dob, ref_date)
        if s.grade not in details:
            details[s.grade] = {}
        if age not in details[s.grade]:
            details[s.grade][age] = []
        details[s.grade][age].append(s)
            
    return render_template('details.html', details=details)

@app.route('/calculator', methods=['GET', 'POST'])
def calculator():
    result = None
    if request.method == 'POST':
        dob_str = request.form.get('dob')
        ref = request.form.get('ref_date', datetime.now().strftime('%d.%m.%Y'))
        if dob_str:
            dob = datetime.strptime(dob_str, '%Y-%m-%d').date()
            result = calculate_age(dob, ref)
    return render_template('calculator.html', result=result)

if __name__ == '__main__':
    app.run(debug=True)