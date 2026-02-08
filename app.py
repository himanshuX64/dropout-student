from flask import Flask, render_template, request, redirect, url_for, jsonify
from database import db, Student
from model import RiskModel
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///dropout_risk.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'supersecretkey'

db.init_app(app)

# Initialize Model
risk_model = RiskModel()

# Ensure database exists
with app.app_context():
    db.create_all()
    # Train model if not present
    if not os.path.exists('dropout_model.pkl'):
        risk_model.train()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/student-form', methods=['GET', 'POST'])
def student_form():
    if request.method == 'POST':
        name = request.form.get('name')
        age = int(request.form.get('age'))
        gpa = float(request.form.get('gpa'))
        attendance = float(request.form.get('attendance'))
        study_hours = float(request.form.get('study_hours'))
        parents_education = int(request.form.get('parents_education'))

        # Predict Risk
        probability, risk_level = risk_model.predict(gpa, attendance, study_hours, parents_education)
        
        # Save to DB
        new_student = Student(
            name=name,
            age=age,
            gpa=gpa,
            attendance=attendance,
            study_hours=study_hours,
            parents_education=parents_education,
            risk_score=probability,
            risk_level=risk_level
        )
        db.session.add(new_student)
        db.session.commit()

        # Redirect to results page instead of dashboard
        return redirect(url_for('student_result', student_id=new_student.id))
    
    return render_template('student_form.html')

@app.route('/student-result/<int:student_id>')
def student_result(student_id):
    student = Student.query.get_or_404(student_id)
    return render_template('student_result.html', student=student)

@app.route('/dashboard')
def dashboard():
    students = Student.query.order_by(Student.risk_score.desc()).all()
    
    total_students = len(students)
    high_risk_count = sum(1 for s in students if s.risk_level == 'High')
    avg_risk = sum(s.risk_score for s in students) / total_students if total_students > 0 else 0

    return render_template('dashboard.html', 
                           students=students, 
                           total_students=total_students, 
                           high_risk_count=high_risk_count,
                           avg_risk=round(avg_risk, 2))

@app.route('/ml-design')
def ml_design():
    return render_template('ml_design.html')

@app.route('/student/<int:student_id>')
def student_detail(student_id):
    student = Student.query.get_or_404(student_id)
    return render_template('student_detail.html', student=student)


if __name__ == '__main__':
    app.run(debug=True)
