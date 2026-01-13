#!/usr/bin/env python3
"""
Machine Learning Model for University of Delaware Soccer Game Outcome Prediction
Uses linear regression and other ML techniques to predict game results
"""

import sqlite3
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib
import json
from typing import Dict, List, Tuple, Any
import warnings
warnings.filterwarnings('ignore')

class UDSoccerPredictionModel:
    def __init__(self, db_path: str = "ud_soccer_games.db"):
        self.db_path = db_path
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_columns = []
        self.model_performance = {}
        
    def load_data(self) -> pd.DataFrame:
        """Load data from SQLite database"""
        conn = sqlite3.connect(self.db_path)
        query = """
        SELECT 
            temperature_f, humidity_percent, wind_speed_mph,
            CASE WHEN precipitation_type = 'None' THEN 0 ELSE 1 END as has_precipitation,
            visibility_miles,
            CASE WHEN game_time = 'Morning' THEN 0 
                 WHEN game_time = 'Afternoon' THEN 1 
                 ELSE 2 END as game_time_encoded,
            CASE WHEN day_of_week IN ('Saturday', 'Sunday') THEN 1 ELSE 0 END as is_weekend,
            CASE WHEN season = 'Fall' THEN 0 ELSE 1 END as is_spring_season,
            possession_percent, shots_total, shots_on_target, shots_off_target, shots_blocked,
            passes_total, passes_completed, pass_accuracy, crosses, corners,
            clearances, interceptions, distance_covered_km, sprints,
            yellow_cards, red_cards, fouls_committed, fouls_received,
            saves_made, goals_conceded,
            crowd_attendance, referee_experience_years,
            CASE WHEN field_condition = 'Excellent' THEN 3
                 WHEN field_condition = 'Good' THEN 2
                 WHEN field_condition = 'Fair' THEN 1
                 ELSE 0 END as field_condition_score,
            CASE WHEN home_away = 'Home' THEN 1 ELSE 0 END as is_home,
            result, goals_scored, goals_difference
        FROM soccer_games
        """
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        return df
    
    def create_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create additional engineered features"""
        df = df.copy()
        
        # Shot efficiency
        df['shot_efficiency'] = df['shots_on_target'] / df['shots_total'].replace(0, 1)
        
        # Possession quality (possession * pass accuracy)
        df['possession_quality'] = df['possession_percent'] * df['pass_accuracy'] / 100
        
        # Defensive pressure (clearances + interceptions)
        df['defensive_pressure'] = df['clearances'] + df['interceptions']
        
        # Weather difficulty score
        df['weather_difficulty'] = (
            df['wind_speed_mph'] * 0.1 + 
            df['has_precipitation'] * 2 + 
            (100 - df['visibility_miles']) * 0.1
        )
        
        # Team performance score
        df['performance_score'] = (
            df['possession_percent'] * 0.2 +
            df['shot_efficiency'] * 100 * 0.3 +
            df['pass_accuracy'] * 0.3 +
            df['sprints'] * 0.1 +
            df['distance_covered_km'] * 2
        )
        
        # Discipline score (negative impact)
        df['discipline_score'] = df['yellow_cards'] * 0.5 + df['red_cards'] * 2 + df['fouls_committed'] * 0.1
        
        return df
    
    def prepare_features(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare features for machine learning"""
        # Feature columns for prediction
        self.feature_columns = [
            'temperature_f', 'humidity_percent', 'wind_speed_mph', 'has_precipitation',
            'visibility_miles', 'game_time_encoded', 'is_weekend', 'is_spring_season',
            'possession_percent', 'shots_total', 'shots_on_target', 'shots_off_target',
            'shots_blocked', 'passes_total', 'passes_completed', 'pass_accuracy',
            'crosses', 'corners', 'clearances', 'interceptions', 'distance_covered_km',
            'sprints', 'yellow_cards', 'red_cards', 'fouls_committed', 'fouls_received',
            'saves_made', 'goals_conceded', 'crowd_attendance', 'referee_experience_years',
            'field_condition_score', 'is_home', 'shot_efficiency', 'possession_quality',
            'defensive_pressure', 'weather_difficulty', 'performance_score', 'discipline_score'
        ]
        
        # Prepare features
        X = df[self.feature_columns].values
        
        # Prepare target (result)
        le_result = LabelEncoder()
        y = le_result.fit_transform(df['result'])
        self.label_encoders['result'] = le_result
        
        return X, y
    
    def train_model(self, test_size: float = 0.2, random_state: int = 42):
        """Train the prediction model"""
        print("Loading and preparing data...")
        df = self.load_data()
        df = self.create_features(df)
        
        print("Preparing features...")
        X, y = self.prepare_features(df)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train multiple models and select the best
        models = {
            'Logistic Regression': LogisticRegression(random_state=random_state, max_iter=1000),
            'Random Forest': RandomForestClassifier(random_state=random_state, n_estimators=100)
        }
        
        best_model = None
        best_score = 0
        best_name = ""
        
        print("Training models...")
        for name, model in models.items():
            print(f"Training {name}...")
            
            # Cross-validation
            cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5)
            mean_cv_score = cv_scores.mean()
            
            # Train on full training set
            model.fit(X_train_scaled, y_train)
            
            # Test performance
            y_pred = model.predict(X_test_scaled)
            test_accuracy = accuracy_score(y_test, y_pred)
            
            print(f"{name} - CV Score: {mean_cv_score:.3f}, Test Accuracy: {test_accuracy:.3f}")
            
            if test_accuracy > best_score:
                best_score = test_accuracy
                best_model = model
                best_name = name
        
        self.model = best_model
        self.model_performance = {
            'model_name': best_name,
            'accuracy': best_score,
            'feature_importance': self.get_feature_importance()
        }
        
        print(f"\nBest model: {best_name} with accuracy: {best_score:.3f}")
        
        # Save model
        self.save_model()
        
        return best_model, best_score
    
    def get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance from the trained model"""
        if self.model is None:
            return {}
        
        if hasattr(self.model, 'feature_importances_'):
            # Random Forest
            importance_dict = dict(zip(self.feature_columns, self.model.feature_importances_))
        elif hasattr(self.model, 'coef_'):
            # Logistic Regression
            importance_dict = dict(zip(self.feature_columns, abs(self.model.coef_[0])))
        else:
            return {}
        
        # Sort by importance
        return dict(sorted(importance_dict.items(), key=lambda x: x[1], reverse=True))
    
    def predict_game_outcome(self, game_features: Dict[str, Any]) -> Dict[str, Any]:
        """Predict the outcome of a single game"""
        if self.model is None:
            raise ValueError("Model not trained. Call train_model() first.")
        
        # Convert input to DataFrame
        input_df = pd.DataFrame([game_features])
        
        # Create features
        input_df = self.create_features(input_df)
        
        # Ensure all required columns are present
        for col in self.feature_columns:
            if col not in input_df.columns:
                input_df[col] = 0  # Default value for missing columns
        
        # Prepare features
        X = input_df[self.feature_columns].values
        X_scaled = self.scaler.transform(X)
        
        # Make prediction
        prediction_proba = self.model.predict_proba(X_scaled)[0]
        prediction_class = self.model.predict(X_scaled)[0]
        
        # Convert back to result labels
        result_labels = self.label_encoders['result'].classes_
        predicted_result = result_labels[prediction_class]
        
        # Calculate probabilities for each outcome
        probabilities = {
            result_labels[i]: prob for i, prob in enumerate(prediction_proba)
        }
        
        return {
            'predicted_result': predicted_result,
            'probabilities': probabilities,
            'confidence': max(prediction_proba)
        }
    
    def save_model(self):
        """Save the trained model and scaler"""
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'label_encoders': self.label_encoders,
            'feature_columns': self.feature_columns,
            'performance': self.model_performance
        }
        joblib.dump(model_data, 'ud_soccer_model.pkl')
        print("Model saved to ud_soccer_model.pkl")
    
    def load_model(self):
        """Load a previously trained model"""
        try:
            model_data = joblib.load('ud_soccer_model.pkl')
            self.model = model_data['model']
            self.scaler = model_data['scaler']
            self.label_encoders = model_data['label_encoders']
            self.feature_columns = model_data['feature_columns']
            self.model_performance = model_data['performance']
            print("Model loaded successfully")
            return True
        except FileNotFoundError:
            print("No saved model found")
            return False
    
    def get_model_insights(self) -> Dict[str, Any]:
        """Get insights about the model and data"""
        if not self.model_performance:
            return {}
        
        insights = {
            'model_name': self.model_performance.get('model_name', 'Unknown'),
            'accuracy': self.model_performance.get('accuracy', 0),
            'top_features': list(self.model_performance.get('feature_importance', {}).items())[:10]
        }
        
        return insights
    
    def generate_sample_prediction(self) -> Dict[str, Any]:
        """Generate a sample prediction with realistic values"""
        sample_features = {
            'temperature_f': 65,
            'humidity_percent': 60,
            'wind_speed_mph': 8,
            'has_precipitation': 0,
            'visibility_miles': 9.5,
            'game_time_encoded': 1,  # Afternoon
            'is_weekend': 1,  # Weekend game
            'is_spring_season': 0,  # Fall season
            'possession_percent': 55,
            'shots_total': 12,
            'shots_on_target': 5,
            'shots_off_target': 4,
            'shots_blocked': 3,
            'passes_total': 400,
            'passes_completed': 320,
            'pass_accuracy': 80,
            'crosses': 15,
            'corners': 6,
            'clearances': 25,
            'interceptions': 12,
            'distance_covered_km': 10.5,
            'sprints': 120,
            'yellow_cards': 2,
            'red_cards': 0,
            'fouls_committed': 12,
            'fouls_received': 10,
            'saves_made': 3,
            'goals_conceded': 1,
            'crowd_attendance': 1200,
            'referee_experience_years': 8,
            'field_condition_score': 2,  # Good
            'is_home': 1  # Home game
        }
        
        return self.predict_game_outcome(sample_features)

def main():
    """Main function to train and test the model"""
    model = UDSoccerPredictionModel()
    
    # Try to load existing model first
    if not model.load_model():
        print("Training new model...")
        model.train_model()
    
    # Get model insights
    insights = model.get_model_insights()
    print(f"\nModel Insights:")
    print(f"Model: {insights['model_name']}")
    print(f"Accuracy: {insights['accuracy']:.3f}")
    print(f"Top Features:")
    for feature, importance in insights['top_features']:
        print(f"  {feature}: {importance:.3f}")
    
    # Generate sample prediction
    print(f"\nSample Prediction:")
    sample_pred = model.generate_sample_prediction()
    print(f"Predicted Result: {sample_pred['predicted_result']}")
    print(f"Confidence: {sample_pred['confidence']:.3f}")
    print(f"Probabilities:")
    for result, prob in sample_pred['probabilities'].items():
        print(f"  {result}: {prob:.3f}")

if __name__ == "__main__":
    main()
