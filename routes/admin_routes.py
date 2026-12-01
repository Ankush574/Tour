from flask import Blueprint, jsonify
from data.destinations import DESTINATIONS, REVIEWS, HISTORICAL_DATA
from models.trend_predictor import trend_predictor
from models.sentiment_analyzer import sentiment_analyzer
from models.fake_review_detector import fake_review_detector
from models.health_score_calculator import health_score_calculator

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/dashboard', methods=['GET'])
def admin_dashboard():
    """Get admin dashboard statistics"""
    total_destinations = len(DESTINATIONS)
    total_reviews = len(REVIEWS)
    
    # Calculate average health score
    avg_health = sum(d.get('health_score', 75) for d in DESTINATIONS) / total_destinations
    
    # Count hidden gems
    hidden_gems = sum(1 for d in DESTINATIONS if d.get('hidden_gem', False))
    
    # Calculate average satisfaction
    avg_satisfaction = sum(d.get('tourist_satisfaction', 75) for d in DESTINATIONS) / total_destinations
    
    return jsonify({
        'success': True,
        'data': {
            'total_destinations': total_destinations,
            'total_reviews': total_reviews,
            'average_health_score': round(avg_health, 1),
            'hidden_gems_count': hidden_gems,
            'average_satisfaction': round(avg_satisfaction, 1)
        }
    })

@admin_bp.route('/trend-prediction/<int:destination_id>', methods=['GET'])
def get_trend_prediction(destination_id):
    """Get tourism trend prediction for a destination"""
    try:
        historical = HISTORICAL_DATA.get(destination_id)
        if not historical:
            return jsonify({
                'success': True,
                'data': {
                    'destination_id': destination_id,
                    'trend': 'No historical data available',
                    'predictions': []
                }
            })
        
        # Train and predict
        trend = trend_predictor.predict_trend(historical)
        predictions = trend_predictor.predict_next_months(historical, months=6)
        
        return jsonify({
            'success': True,
            'data': {
                'destination_id': destination_id,
                'trend': trend,
                'predictions': predictions
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@admin_bp.route('/sentiment-analysis/<int:destination_id>', methods=['GET'])
def get_sentiment_analysis(destination_id):
    """Get sentiment analysis for a destination's reviews"""
    try:
        reviews = [r for r in REVIEWS if r['destination_id'] == destination_id]
        analysis = sentiment_analyzer.analyze_reviews(reviews)
        
        return jsonify({
            'success': True,
            'data': {
                'destination_id': destination_id,
                'analysis': analysis
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@admin_bp.route('/fake-review-detection/<int:destination_id>', methods=['GET'])
def detect_fake_reviews(destination_id):
    """Detect fake reviews for a destination"""
    try:
        reviews = [r for r in REVIEWS if r['destination_id'] == destination_id]
        detection = fake_review_detector.analyze_reviews_batch(reviews)
        
        return jsonify({
            'success': True,
            'data': {
                'destination_id': destination_id,
                'detection': detection
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@admin_bp.route('/health-score/<int:destination_id>', methods=['GET'])
def get_health_score(destination_id):
    """Get health score for a destination"""
    try:
        destination = next((d for d in DESTINATIONS if d['id'] == destination_id), None)
        if not destination:
            return jsonify({'success': False, 'error': 'Destination not found'}), 404
        
        # Get sentiment data
        reviews = [r for r in REVIEWS if r['destination_id'] == destination_id]
        sentiment_data = sentiment_analyzer.analyze_reviews(reviews) if reviews else None
        
        # Calculate health score
        health_score = health_score_calculator.calculate_health_score(destination, sentiment_data)
        
        return jsonify({
            'success': True,
            'data': {
                'destination_id': destination_id,
                'health_score': health_score
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@admin_bp.route('/all-health-scores', methods=['GET'])
def get_all_health_scores():
    """Get health scores for all destinations"""
    try:
        all_scores = []
        
        for destination in DESTINATIONS:
            reviews = [r for r in REVIEWS if r['destination_id'] == destination['id']]
            sentiment_data = sentiment_analyzer.analyze_reviews(reviews) if reviews else None
            health_score = health_score_calculator.calculate_health_score(destination, sentiment_data)
            
            all_scores.append({
                'destination_id': destination['id'],
                'name': destination['name'],
                'country': destination['country'],
                'health_score': health_score
            })
        
        # Sort by health score
        all_scores.sort(key=lambda x: x['health_score']['health_score'], reverse=True)
        
        return jsonify({
            'success': True,
            'data': all_scores
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@admin_bp.route('/safety-alerts', methods=['GET'])
def get_safety_alerts():
    """Get safety alerts for destinations"""
    alerts = []
    
    for destination in DESTINATIONS:
        if destination.get('safety_score', 100) < 75:
            alerts.append({
                'destination_id': destination['id'],
                'name': destination['name'],
                'country': destination['country'],
                'safety_score': destination['safety_score'],
                'weather_risks': destination.get('weather_risks', []),
                'severity': 'High' if destination['safety_score'] < 60 else 'Medium'
            })
    
    return jsonify({
        'success': True,
        'data': alerts
    })

@admin_bp.route('/destination-problems', methods=['GET'])
def get_destination_problems():
    """Get problems identified at destinations"""
    problems = []
    
    for destination in DESTINATIONS:
        dest_problems = []
        
        # Check cleanliness
        if destination.get('cleanliness_score', 100) < 70:
            dest_problems.append('Cleanliness issues')
        
        # Check crowd level
        if destination.get('crowd_level') in ['High', 'Very High']:
            dest_problems.append('Overcrowding')
        
        # Check satisfaction
        if destination.get('tourist_satisfaction', 100) < 70:
            dest_problems.append('Low tourist satisfaction')
        
        # Check weather risks
        if destination.get('weather_risks'):
            dest_problems.extend(destination['weather_risks'])
        
        if dest_problems:
            problems.append({
                'destination_id': destination['id'],
                'name': destination['name'],
                'country': destination['country'],
                'problems': dest_problems
            })
    
    return jsonify({
        'success': True,
        'data': problems
    })
