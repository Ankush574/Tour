import numpy as np
from sklearn.ensemble import RandomForestRegressor
import joblib
from datetime import datetime, timedelta

class CrowdPredictor:
    """Predict crowd levels at destinations"""
    
    def __init__(self):
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.is_trained = False
        
        # Seasonal factors (month index 0-11)
        self.seasonal_factors = {
            0: 0.6,   # January - Low
            1: 0.7,   # February - Low
            2: 0.8,   # March - Medium
            3: 0.9,   # April - Medium
            4: 1.0,   # May - High
            5: 1.2,   # June - High
            6: 1.3,   # July - Peak
            7: 1.2,   # August - High
            8: 1.0,   # September - Medium
            9: 0.9,   # October - Medium
            10: 0.8,  # November - Low
            11: 0.7   # December - Low
        }
        
        # Day of week factors
        self.day_factors = {
            0: 0.7,   # Monday
            1: 0.8,   # Tuesday
            2: 0.8,   # Wednesday
            3: 0.9,   # Thursday
            4: 1.0,   # Friday
            5: 1.3,   # Saturday
            6: 1.2    # Sunday
        }
    
    def prepare_features(self, destination_data, date):
        """Prepare features for crowd prediction"""
        month = date.month - 1  # 0-11
        day_of_week = date.weekday()  # 0-6
        day_of_month = date.day
        
        # Check if it's a holiday (simplified)
        is_holiday = self._is_holiday(date)
        
        features = [
            month,
            day_of_week,
            day_of_month,
            int(is_holiday),
            destination_data.get('popularity_trend', 'Stable') == 'Rising',
            destination_data.get('hidden_gem', False)
        ]
        
        return np.array(features)
    
    def _is_holiday(self, date):
        """Check if date is a major holiday (simplified)"""
        holidays = [
            (12, 25),  # Christmas
            (1, 1),    # New Year
            (7, 4),    # Independence Day (US)
            (12, 31)   # New Year's Eve
        ]
        return (date.month, date.day) in holidays
    
    def predict_crowd_level(self, destination_data, date):
        """Predict crowd level for a specific date"""
        features = self.prepare_features(destination_data, date)
        
        # Base crowd level from destination
        base_crowd = destination_data.get('crowd_level', 'Medium')
        base_value = {'Low': 0.3, 'Medium': 0.6, 'High': 0.9, 'Very Low': 0.1}.get(base_crowd, 0.6)
        
        # Apply seasonal factor
        month = date.month - 1
        seasonal_factor = self.seasonal_factors.get(month, 1.0)
        
        # Apply day of week factor
        day_factor = self.day_factors.get(date.weekday(), 1.0)
        
        # Calculate predicted crowd
        predicted_crowd = base_value * seasonal_factor * day_factor
        
        # Adjust for popularity trend
        if destination_data.get('popularity_trend') == 'Rising':
            predicted_crowd *= 1.1
        elif destination_data.get('popularity_trend') == 'Emerging':
            predicted_crowd *= 1.2
        
        # Adjust for hidden gems (less crowded)
        if destination_data.get('hidden_gem'):
            predicted_crowd *= 0.7
        
        # Normalize to 0-1
        predicted_crowd = min(1.0, max(0.0, predicted_crowd))
        
        # Convert to crowd level
        if predicted_crowd < 0.3:
            return "Very Low", predicted_crowd
        elif predicted_crowd < 0.5:
            return "Low", predicted_crowd
        elif predicted_crowd < 0.7:
            return "Medium", predicted_crowd
        elif predicted_crowd < 0.85:
            return "High", predicted_crowd
        else:
            return "Very High", predicted_crowd
    
    def find_best_dates(self, destination_data, start_date, days=30):
        """Find least crowded dates within a period"""
        best_dates = []
        current_date = start_date
        
        for _ in range(days):
            crowd_level, crowd_value = self.predict_crowd_level(destination_data, current_date)
            best_dates.append({
                'date': current_date.strftime('%Y-%m-%d'),
                'crowd_level': crowd_level,
                'crowd_value': crowd_value
            })
            current_date += timedelta(days=1)
        
        # Sort by crowd value (ascending)
        best_dates.sort(key=lambda x: x['crowd_value'])
        
        return best_dates[:7]  # Return top 7 best dates

# Singleton instance
crowd_predictor = CrowdPredictor()
