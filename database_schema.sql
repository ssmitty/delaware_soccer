-- University of Delaware Soccer Games Database Schema
-- This database contains synthetic data for UD soccer games with various coefficients

CREATE TABLE soccer_games (
    game_id INTEGER PRIMARY KEY AUTOINCREMENT,
    game_date DATE NOT NULL,
    opponent VARCHAR(100) NOT NULL,
    home_away VARCHAR(10) NOT NULL CHECK (home_away IN ('Home', 'Away')),
    
    -- Weather Conditions
    temperature_f INTEGER NOT NULL,
    humidity_percent INTEGER NOT NULL,
    wind_speed_mph INTEGER NOT NULL,
    precipitation_type VARCHAR(20) CHECK (precipitation_type IN ('None', 'Light Rain', 'Heavy Rain', 'Snow')),
    visibility_miles DECIMAL(3,1) NOT NULL,
    
    -- Game Time Factors
    game_time VARCHAR(10) NOT NULL CHECK (game_time IN ('Morning', 'Afternoon', 'Evening')),
    day_of_week VARCHAR(10) NOT NULL,
    season VARCHAR(10) NOT NULL CHECK (season IN ('Fall', 'Spring')),
    
    -- Team Performance Statistics
    possession_percent DECIMAL(5,2) NOT NULL CHECK (possession_percent >= 0 AND possession_percent <= 100),
    shots_total INTEGER NOT NULL CHECK (shots_total >= 0),
    shots_on_target INTEGER NOT NULL CHECK (shots_on_target >= 0 AND shots_on_target <= shots_total),
    shots_off_target INTEGER NOT NULL CHECK (shots_off_target >= 0),
    shots_blocked INTEGER NOT NULL CHECK (shots_blocked >= 0),
    
    -- Defensive Statistics
    goals_conceded INTEGER NOT NULL CHECK (goals_conceded >= 0),
    saves_made INTEGER NOT NULL CHECK (saves_made >= 0),
    clearances INTEGER NOT NULL CHECK (clearances >= 0),
    interceptions INTEGER NOT NULL CHECK (interceptions >= 0),
    
    -- Discipline Statistics
    yellow_cards INTEGER NOT NULL CHECK (yellow_cards >= 0),
    red_cards INTEGER NOT NULL CHECK (red_cards >= 0),
    fouls_committed INTEGER NOT NULL CHECK (fouls_committed >= 0),
    fouls_received INTEGER NOT NULL CHECK (fouls_received >= 0),
    
    -- Advanced Statistics
    passes_total INTEGER NOT NULL CHECK (passes_total >= 0),
    passes_completed INTEGER NOT NULL CHECK (passes_completed >= 0 AND passes_completed <= passes_total),
    pass_accuracy DECIMAL(5,2) NOT NULL CHECK (pass_accuracy >= 0 AND pass_accuracy <= 100),
    crosses INTEGER NOT NULL CHECK (crosses >= 0),
    corners INTEGER NOT NULL CHECK (corners >= 0),
    
    -- Physical Statistics
    distance_covered_km DECIMAL(4,2) NOT NULL CHECK (distance_covered_km >= 0),
    sprints INTEGER NOT NULL CHECK (sprints >= 0),
    
    -- Game Outcome
    result VARCHAR(10) NOT NULL CHECK (result IN ('Win', 'Loss', 'Draw')),
    goals_scored INTEGER NOT NULL CHECK (goals_scored >= 0),
    goals_difference INTEGER NOT NULL,
    
    -- Additional Context
    crowd_attendance INTEGER CHECK (crowd_attendance >= 0),
    referee_experience_years INTEGER NOT NULL CHECK (referee_experience_years >= 0),
    field_condition VARCHAR(20) CHECK (field_condition IN ('Excellent', 'Good', 'Fair', 'Poor')),
    
    -- Calculated Fields
    shots_efficiency DECIMAL(5,2) GENERATED ALWAYS AS (
        CASE 
            WHEN shots_total > 0 THEN (shots_on_target * 100.0 / shots_total)
            ELSE 0 
        END
    ),
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better query performance
CREATE INDEX idx_game_date ON soccer_games(game_date);
CREATE INDEX idx_result ON soccer_games(result);
CREATE INDEX idx_opponent ON soccer_games(opponent);
CREATE INDEX idx_home_away ON soccer_games(home_away);
CREATE INDEX idx_season ON soccer_games(season);
