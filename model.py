import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from faker import Faker
import pickle
import os

MODEL_PATH = 'dropout_model.pkl'

class RiskModel:
    def __init__(self):
        self.model = None
        self.load()

    def generate_dummy_data(self, num_samples=500):
        fake = Faker()
        data = []
        for _ in range(num_samples):
            # Simulate correlation: 
            # Low GPA + Low Attendance + Low Parent Ed -> Higher Risk (Label 1)
            
            gpa = np.round(np.random.uniform(1.0, 10.0), 2)
            attendance = np.random.randint(40, 100)
            study_hours = np.random.randint(0, 20)
            parents_education = np.random.choice([0, 1, 2, 3]) # 0=None, 3=PhD
            
            # Simple heuristic for ground truth generation
            risk_score = 0
            if gpa < 2.5: risk_score += 3
            if attendance < 70: risk_score += 4
            if study_hours < 5: risk_score += 2
            if parents_education < 1: risk_score += 1
            
            # Label: 1 if risk score is high, 0 otherwise
            dropout = 1 if risk_score >= 5 else 0
            
            data.append([gpa, attendance, study_hours, parents_education, dropout])
            
        return pd.DataFrame(data, columns=['gpa', 'attendance', 'study_hours', 'parents_education', 'dropout'])

    def train(self):
        print("Training new model with dummy data...")
        df = self.generate_dummy_data()
        X = df.drop('dropout', axis=1)
        y = df['dropout']
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.model.fit(X_train, y_train)
        
        self.save()
        print("Model trained and saved.")

    def predict(self, gpa, attendance, study_hours, parents_education):
        if not self.model:
            self.train()
            
        features = np.array([[gpa, attendance, study_hours, parents_education]])
        prediction = self.model.predict(features)[0]
        probability = self.model.predict_proba(features)[0][1] # Probability of class 1 (Dropout)
        
        risk_level = "High" if probability > 0.6 else "Medium" if probability > 0.3 else "Low"
        
        return probability, risk_level

    def save(self):
        with open(MODEL_PATH, 'wb') as f:
            pickle.dump(self.model, f)

    def load(self):
        if os.path.exists(MODEL_PATH):
            with open(MODEL_PATH, 'rb') as f:
                self.model = pickle.load(f)
        else:
            print("No model found. It will be trained on first use.")
