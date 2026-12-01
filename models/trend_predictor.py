import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
import joblib
import os

class TrendPredictor:
    """Predict tourism trends using machine learning"""
    
    def __init__(self):
        self.model = LinearRegression()
        self.poly_features = PolynomialFeatures(degree=2)
        self.is_trained = False
        
    def prepare_features(self, historical_data):
        """Prepare features for prediction"""
        monthly = historical_data.get('monthly_visitors', [])
        yearly_growth = historical_data.get('yearly_growth', [])
        
        # Create features from historical data
        features = []
        for i in range(len(monthly)):
            month_index = i % 12
            year_index = i // 12
            
            # Features: month, year, previous month visitors, growth rate
            prev_month = monthly[i-1] if i > 0 else monthly[0]
            growth_rate = yearly_growth[year_index] if year_index < len(yearly_growth) else yearly_growth[-1]
            
            feature_row = [
                month_index,
                year_index,
                prev_month / 1000000,  # Normalize
                growth_rate
            ]
            features.append(feature_row)
        
        return np.array(features)
    
    def train(self, historical_data):
        """Train the model with historical data"""
        features = self.prepare_features(historical_data)
        monthly = historical_data.get('monthly_visitors', [])
        
        # Use polynomial features for better prediction
        X_poly = self.poly_features.fit_transform(features)
        y = np.array(monthly)
        
        self.model.fit(X_poly, y)
        self.is_trained = True
        
        return self.model.score(X_poly, y)
    
    def predict_next_months(self, historical_data, months=6):
        """Predict visitor numbers for next months"""
        if not self.is_trained:
            self.train(historical_data)
        
        features = self.prepare_features(historical_data)
        last_feature = features[-1]
        
        predictions = []
        for i in range(months):
            next_month = (last_feature[0] + 1) % 12
            next_year = last_feature[1] + (1 if last_feature[0] == 11 else 0)
            growth_rate = historical_data.get('yearly_growth', [0.05])[-1]
            
            new_feature = [
                next_month,
                next_year,
                last_feature[2] * (1 + growth_rate),
                growth_rate
            ]
            
            X_poly = self.poly_features.transform([new_feature])
            prediction = self.model.predict(X_poly)[0]
            predictions.append(max(0, int(prediction)))
            
            last_feature = new_feature
        
        return predictions
    
    def predict_trend(self, historical_data):
        """Predict overall trend direction"""
        predictions = self.predict_next_months(historical_data, months=3)
        current_avg = np.mean(historical_data['monthly_visitors'][-3:])
        predicted_avg = np.mean(predictions)
        
        if predicted_avg > current_avg * 1.1:
            return "Rising"
        elif predicted_avg < current_avg * 0.9:
            return "Declining"
        else:
            return "Stable"

# Singleton instance
trend_predictor = TrendPredictor()
