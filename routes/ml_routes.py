from flask import Blueprint, jsonify, request
from data.destinations import DESTINATIONS, REVIEWS, HISTORICAL_DATA
from models.trend_predictor import trend_predictor
from models.crowd_predictor import crowd_predictor
from models.sentiment_analyzer import sentiment_analyzer
from models.fake_review_detector import fake_review_detector
from models.health_score_calculator import health_score_calculator
from models.recommendation_engine import recommendation_engine
from datetime import datetime, timedelta

ml_bp = Blueprint('ml', __name__)

@ml_bp.route('/predict-trends', methods=['POST'])
def predict_trends():
    """Predict tourism trends for multiple destinations"""
    try:
        data = request.json
        destination_ids = data.get('destination_ids', [])
        
        predictions = []
        for dest_id in destination_ids:
            historical = HISTORICAL_DATA.get(dest_id)
            if historical:
                trend = trend_predictor.predict_trend(historical)
                next_month_predictions = trend_predictor.predict_next_months(historical, months=6)
                predictions.append({
                    'destination_id': dest_id,
                    'trend': trend,
                    'predictions': next_month_predictions
                })
        
        return jsonify({
            'success': True,
            'data': predictions
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@ml_bp.route('/predict-crowds', methods=['POST'])
def predict_crowds():
    """Predict crowd levels for multiple destinations"""
    try:
        data = request.json
        destination_ids = data.get('destination_ids', [])
        date_str = data.get('date')
        
        if date_str:
            date = datetime.strptime(date_str, '%Y-%m-%d').date()
        else:
            date = datetime.now().date()
        
        predictions = []
        for dest_id in destination_ids:
            destination = next((d for d in DESTINATIONS if d['id'] == dest_id), None)
            if destination:
                crowd_level, crowd_value = crowd_predictor.predict_crowd_level(destination, date)
                predictions.append({
                    'destination_id': dest_id,
                    'date': date.strftime('%Y-%m-%d'),
                    'crowd_level': crowd_level,
                    'crowd_value': round(crowd_value, 3)
                })
        
        return jsonify({
            'success': True,
            'data': predictions
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@ml_bp.route('/analyze-sentiment', methods=['POST'])
def analyze_sentiment():
    """Analyze sentiment for reviews"""
    try:
        data = request.json
        destination_id = data.get('destination_id')
        
        reviews = [r for r in REVIEWS if r['destination_id'] == destination_id]
        analysis = sentiment_analyzer.analyze_reviews(reviews)
        
        return jsonify({
            'success': True,
            'data': analysis
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@ml_bp.route('/detect-fake-reviews', methods=['POST'])
def detect_fake_reviews():
    """Detect fake reviews"""
    try:
        data = request.json
        destination_id = data.get('destination_id')
        
        reviews = [r for r in REVIEWS if r['destination_id'] == destination_id]
        detection = fake_review_detector.analyze_reviews_batch(reviews)
        
        return jsonify({
            'success': True,
            'data': detection
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@ml_bp.route('/calculate-health-scores', methods=['POST'])
def calculate_health_scores():
    """Calculate health scores for destinations"""
    try:
        data = request.json
        destination_ids = data.get('destination_ids', [])
        
        scores = []
        for dest_id in destination_ids:
            destination = next((d for d in DESTINATIONS if d['id'] == dest_id), None)
            if destination:
                reviews = [r for r in REVIEWS if r['destination_id'] == dest_id]
                sentiment_data = sentiment_analyzer.analyze_reviews(reviews) if reviews else None
                health_score = health_score_calculator.calculate_health_score(destination, sentiment_data)
                scores.append({
                    'destination_id': dest_id,
                    'health_score': health_score
                })
        
        return jsonify({
            'success': True,
            'data': scores
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@ml_bp.route('/smart-recommendations', methods=['POST'])
def smart_recommendations():
    """Get smart recommendations based on preferences"""
    try:
        preferences = request.json
        recommendations = recommendation_engine.get_recommendations(preferences, DESTINATIONS)
        
        return jsonify({
            'success': True,
            'data': recommendations
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
