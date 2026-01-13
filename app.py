#!/usr/bin/env python3
"""
Web Application for University of Delaware Soccer Game Prediction
Flask-based UI for inputting game statistics and viewing predictions
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for
import sqlite3
import pandas as pd
import json
from prediction_model import UDSoccerPredictionModel
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'ud_soccer_prediction_secret_key'

# Global model instance
prediction_model = None

def initialize_model():
    """Initialize the prediction model"""
    global prediction_model
    prediction_model = UDSoccerPredictionModel()
    
    # Try to load existing model, otherwise train new one
    if not prediction_model.load_model():
        print("Training new model...")
        prediction_model.train_model()
    
    return prediction_model

@app.route('/')
def index():
    """Main page with game prediction form"""
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    """Handle game prediction request"""
    try:
        # Get form data
        form_data = request.form.to_dict()
        
        # Convert string inputs to appropriate types
        game_features = {
            'temperature_f': int(form_data.get('temperature_f', 65)),
            'humidity_percent': int(form_data.get('humidity_percent', 60)),
            'wind_speed_mph': int(form_data.get('wind_speed_mph', 8)),
            'has_precipitation': 1 if form_data.get('precipitation_type') != 'None' else 0,
            'visibility_miles': float(form_data.get('visibility_miles', 9.5)),
            'game_time_encoded': {'Morning': 0, 'Afternoon': 1, 'Evening': 2}[form_data.get('game_time', 'Afternoon')],
            'is_weekend': 1 if form_data.get('day_of_week') in ['Saturday', 'Sunday'] else 0,
            'is_spring_season': 1 if form_data.get('season') == 'Spring' else 0,
            'possession_percent': float(form_data.get('possession_percent', 55)),
            'shots_total': int(form_data.get('shots_total', 12)),
            'shots_on_target': int(form_data.get('shots_on_target', 5)),
            'shots_off_target': int(form_data.get('shots_off_target', 4)),
            'shots_blocked': int(form_data.get('shots_blocked', 3)),
            'passes_total': int(form_data.get('passes_total', 400)),
            'passes_completed': int(form_data.get('passes_completed', 320)),
            'pass_accuracy': float(form_data.get('pass_accuracy', 80)),
            'crosses': int(form_data.get('crosses', 15)),
            'corners': int(form_data.get('corners', 6)),
            'clearances': int(form_data.get('clearances', 25)),
            'interceptions': int(form_data.get('interceptions', 12)),
            'distance_covered_km': float(form_data.get('distance_covered_km', 10.5)),
            'sprints': int(form_data.get('sprints', 120)),
            'yellow_cards': int(form_data.get('yellow_cards', 2)),
            'red_cards': int(form_data.get('red_cards', 0)),
            'fouls_committed': int(form_data.get('fouls_committed', 12)),
            'fouls_received': int(form_data.get('fouls_received', 10)),
            'saves_made': int(form_data.get('saves_made', 3)),
            'goals_conceded': int(form_data.get('goals_conceded', 1)),
            'crowd_attendance': int(form_data.get('crowd_attendance', 1200)),
            'referee_experience_years': int(form_data.get('referee_experience_years', 8)),
            'field_condition_score': {'Excellent': 3, 'Good': 2, 'Fair': 1, 'Poor': 0}[form_data.get('field_condition', 'Good')],
            'is_home': 1 if form_data.get('home_away') == 'Home' else 0
        }
        
        # Make prediction
        prediction = prediction_model.predict_game_outcome(game_features)
        
        # Add form data to prediction for display
        prediction['input_data'] = form_data
        
        return render_template('prediction_result.html', prediction=prediction)
        
    except Exception as e:
        return render_template('error.html', error=str(e))

@app.route('/api/predict', methods=['POST'])
def api_predict():
    """API endpoint for predictions"""
    try:
        data = request.get_json()
        
        # Convert API data to game features
        game_features = {
            'temperature_f': data.get('temperature_f', 65),
            'humidity_percent': data.get('humidity_percent', 60),
            'wind_speed_mph': data.get('wind_speed_mph', 8),
            'has_precipitation': 1 if data.get('precipitation_type') != 'None' else 0,
            'visibility_miles': data.get('visibility_miles', 9.5),
            'game_time_encoded': {'Morning': 0, 'Afternoon': 1, 'Evening': 2}.get(data.get('game_time', 'Afternoon'), 1),
            'is_weekend': 1 if data.get('day_of_week') in ['Saturday', 'Sunday'] else 0,
            'is_spring_season': 1 if data.get('season') == 'Spring' else 0,
            'possession_percent': data.get('possession_percent', 55),
            'shots_total': data.get('shots_total', 12),
            'shots_on_target': data.get('shots_on_target', 5),
            'shots_off_target': data.get('shots_off_target', 4),
            'shots_blocked': data.get('shots_blocked', 3),
            'passes_total': data.get('passes_total', 400),
            'passes_completed': data.get('passes_completed', 320),
            'pass_accuracy': data.get('pass_accuracy', 80),
            'crosses': data.get('crosses', 15),
            'corners': data.get('corners', 6),
            'clearances': data.get('clearances', 25),
            'interceptions': data.get('interceptions', 12),
            'distance_covered_km': data.get('distance_covered_km', 10.5),
            'sprints': data.get('sprints', 120),
            'yellow_cards': data.get('yellow_cards', 2),
            'red_cards': data.get('red_cards', 0),
            'fouls_committed': data.get('fouls_committed', 12),
            'fouls_received': data.get('fouls_received', 10),
            'saves_made': data.get('saves_made', 3),
            'goals_conceded': data.get('goals_conceded', 1),
            'crowd_attendance': data.get('crowd_attendance', 1200),
            'referee_experience_years': data.get('referee_experience_years', 8),
            'field_condition_score': {'Excellent': 3, 'Good': 2, 'Fair': 1, 'Poor': 0}.get(data.get('field_condition', 'Good'), 2),
            'is_home': 1 if data.get('home_away') == 'Home' else 0
        }
        
        prediction = prediction_model.predict_game_outcome(game_features)
        
        return jsonify({
            'success': True,
            'prediction': prediction
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/stats')
def stats():
    """Display database statistics and model performance"""
    try:
        # Get database stats
        conn = sqlite3.connect('ud_soccer_games.db')
        
        # Basic stats
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM soccer_games")
        total_games = cursor.fetchone()[0]
        
        cursor.execute("SELECT result, COUNT(*) FROM soccer_games GROUP BY result")
        results = dict(cursor.fetchall())
        
        cursor.execute("SELECT season, COUNT(*) FROM soccer_games GROUP BY season")
        seasons = dict(cursor.fetchall())
        
        cursor.execute("SELECT home_away, COUNT(*) FROM soccer_games GROUP BY home_away")
        home_away = dict(cursor.fetchall())
        
        # Performance averages
        cursor.execute("""
            SELECT 
                AVG(possession_percent) as avg_possession,
                AVG(shots_total) as avg_shots,
                AVG(pass_accuracy) as avg_pass_accuracy,
                AVG(temperature_f) as avg_temperature,
                AVG(wind_speed_mph) as avg_wind
            FROM soccer_games
        """)
        averages = cursor.fetchone()
        
        conn.close()
        
        # Get model insights
        model_insights = prediction_model.get_model_insights()
        
        stats_data = {
            'total_games': total_games,
            'results': results,
            'seasons': seasons,
            'home_away': home_away,
            'averages': {
                'possession_percent': round(averages[0], 2),
                'shots_total': round(averages[1], 2),
                'pass_accuracy': round(averages[2], 2),
                'temperature_f': round(averages[3], 1),
                'wind_speed_mph': round(averages[4], 1)
            },
            'model': model_insights
        }
        
        return render_template('stats.html', stats=stats_data)
        
    except Exception as e:
        return render_template('error.html', error=str(e))

@app.route('/games')
def games():
    """Display recent games from the database"""
    try:
        conn = sqlite3.connect('ud_soccer_games.db')
        
        query = """
        SELECT 
            game_date, opponent, home_away, result, goals_scored, goals_conceded,
            possession_percent, shots_total, shots_on_target, pass_accuracy,
            temperature_f, wind_speed_mph, precipitation_type
        FROM soccer_games 
        ORDER BY game_date DESC 
        LIMIT 50
        """
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        games_data = df.to_dict('records')
        
        return render_template('games.html', games=games_data)
        
    except Exception as e:
        return render_template('error.html', error=str(e))

@app.route('/api/games')
def api_games():
    """API endpoint to get games data"""
    try:
        conn = sqlite3.connect('ud_soccer_games.db')
        
        query = """
        SELECT 
            game_date, opponent, home_away, result, goals_scored, goals_conceded,
            possession_percent, shots_total, shots_on_target, pass_accuracy,
            temperature_f, wind_speed_mph, precipitation_type
        FROM soccer_games 
        ORDER BY game_date DESC 
        LIMIT 100
        """
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        return jsonify({
            'success': True,
            'games': df.to_dict('records')
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

if __name__ == '__main__':
    # Initialize model on startup
    print("Initializing UD Soccer Prediction System...")
    initialize_model()
    
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    print("Starting web application...")
    app.run(debug=True, host='0.0.0.0', port=5001)
