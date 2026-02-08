from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=True) # Optional, for privacy
    age = db.Column(db.Integer, nullable=False)
    gpa = db.Column(db.Float, nullable=False)
    attendance = db.Column(db.Float, nullable=False) # Percentage 0-100
    study_hours = db.Column(db.Float, nullable=False) # Hours per week
    parents_education = db.Column(db.Integer, nullable=False) # 0: None, 1: High School, 2: Bachelor, 3: Master/PhD
    
    # Prediction results
    risk_score = db.Column(db.Float, nullable=True) # 0.0 to 1.0
    risk_level = db.Column(db.String(20), nullable=True) # Low, Medium, High

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'age': self.age,
            'gpa': self.gpa,
            'attendance': self.attendance,
            'study_hours': self.study_hours,
            'parents_education': self.parents_education,
            'risk_score': self.risk_score,
            'risk_level': self.risk_level
        }
