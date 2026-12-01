from flask import Blueprint, jsonify, request
from data.destinations import DESTINATIONS, REVIEWS
from models.recommendation_engine import recommendation_engine
from models.crowd_predictor import crowd_predictor
from services.destination_alert_service import destination_alert_service
from datetime import datetime, timedelta

tourist_bp = Blueprint('tourist', __name__)

@tourist_bp.route('/destinations', methods=['GET'])
def get_destinations():
    """Get all destinations"""
    return jsonify({
        'success': True,
        'data': DESTINATIONS
    })

@tourist_bp.route('/destinations/<int:destination_id>', methods=['GET'])
def get_destination(destination_id):
    """Get a specific destination"""
    destination = next((d for d in DESTINATIONS if d['id'] == destination_id), None)
    if destination:
        return jsonify({
            'success': True,
            'data': destination
        })
    return jsonify({'success': False, 'error': 'Destination not found'}), 404

@tourist_bp.route('/destination-alerts/<int:destination_id>', methods=['GET'])
def get_destination_alerts(destination_id):
    """Find recent, evidence-backed access and disruption alerts for a destination."""
    destination = next((d for d in DESTINATIONS if d['id'] == destination_id), None)
    if not destination:
        return jsonify({'success': False, 'error': 'Destination not found'}), 404

    return jsonify({
        'success': True,
        'data': destination_alert_service.get_alerts(destination),
    })

@tourist_bp.route('/recommend', methods=['POST'])
def get_recommendations():
    """Get personalized recommendations"""
    try:
        preferences = request.json
        recommendations = recommendation_engine.get_recommendations(preferences, DESTINATIONS)
        
        return jsonify({
            'success': True,
            'data': recommendations
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@tourist_bp.route('/alternatives/<int:destination_id>', methods=['POST'])
def get_alternatives(destination_id):
    """Get alternative destinations"""
    try:
        data = request.json or {}
        budget = data.get('budget', 1000)
        alternatives = recommendation_engine.get_alternatives(destination_id, DESTINATIONS, budget)
        
        return jsonify({
            'success': True,
            'data': alternatives
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@tourist_bp.route('/hidden-destinations', methods=['GET'])
def get_hidden_destinations():
    """Get hidden/underrated destinations"""
    limit = request.args.get('limit', 3, type=int)
    hidden = recommendation_engine.discover_hidden_destinations(DESTINATIONS, limit)
    
    return jsonify({
        'success': True,
        'data': hidden
    })

@tourist_bp.route('/crowd-prediction/<int:destination_id>', methods=['GET'])
def get_crowd_prediction(destination_id):
    """Get crowd prediction for a destination"""
    try:
        destination = next((d for d in DESTINATIONS if d['id'] == destination_id), None)
        if not destination:
            return jsonify({'success': False, 'error': 'Destination not found'}), 404
        
        # Get date from query params or use today
        date_str = request.args.get('date')
        if date_str:
            date = datetime.strptime(date_str, '%Y-%m-%d').date()
        else:
            date = datetime.now().date()
        
        crowd_level, crowd_value = crowd_predictor.predict_crowd_level(destination, date)
        
        return jsonify({
            'success': True,
            'data': {
                'destination_id': destination_id,
                'date': date.strftime('%Y-%m-%d'),
                'crowd_level': crowd_level,
                'crowd_value': round(crowd_value, 3)
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@tourist_bp.route('/best-dates/<int:destination_id>', methods=['GET'])
def get_best_dates(destination_id):
    """Get best dates to visit (least crowded)"""
    try:
        destination = next((d for d in DESTINATIONS if d['id'] == destination_id), None)
        if not destination:
            return jsonify({'success': False, 'error': 'Destination not found'}), 404
        
        start_date = datetime.now().date()
        best_dates = []
        
        for i in range(30):
            current_date = start_date + timedelta(days=i)
            crowd_level, crowd_value = crowd_predictor.predict_crowd_level(destination, current_date)
            best_dates.append({
                'date': current_date.strftime('%Y-%m-%d'),
                'crowd_level': crowd_level,
                'crowd_value': round(crowd_value, 3)
            })
        
        # Sort by crowd value and return top 7
        best_dates.sort(key=lambda x: x['crowd_value'])
        
        return jsonify({
            'success': True,
            'data': best_dates[:7]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@tourist_bp.route('/reviews/<int:destination_id>', methods=['GET'])
def get_reviews(destination_id):
    """Get reviews for a destination"""
    reviews = [r for r in REVIEWS if r['destination_id'] == destination_id]
    
    return jsonify({
        'success': True,
        'data': reviews
    })
