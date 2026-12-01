from datetime import datetime, timedelta
from models.crowd_predictor import crowd_predictor

class RecommendationEngine:
    """Generate smart travel recommendations"""
    
    def __init__(self):
        pass
    
    def get_recommendations(self, user_preferences, destinations):
        """Get personalized recommendations based on user preferences"""
        budget = user_preferences.get('budget', 1000)
        days = user_preferences.get('days', 7)
        activities = user_preferences.get('activities', [])
        preferred_season = user_preferences.get('season', 'Any')
        max_crowd_level = user_preferences.get('max_crowd_level', 'High')
        user_location = user_preferences.get('user_location')
        
        recommendations = []
        seen_destinations = set()  # Track unique destinations
        
        for dest in destinations:
            # Skip if already recommended
            if dest['id'] in seen_destinations:
                continue
            
            # Calculate match score based on all criteria (no hard filters)
            match_score = 100
            total_cost = dest['average_cost_per_day'] * days
            
            # Budget factor (penalty if over budget, but not a hard filter)
            if total_cost > budget:
                budget_overage = (total_cost - budget) / budget
                match_score -= min(50, budget_overage * 100)
            else:
                # Bonus if within budget
                budget_utilization = total_cost / budget
                if budget_utilization > 0.7:
                    match_score += 5
            
            # Season factor (bonus if matches preferred season)
            if preferred_season != 'Any':
                if preferred_season in dest.get('best_season', []):
                    match_score += 10
            
            # Crowd level factor (bonus if less crowded)
            crowd_hierarchy = {'Very Low': 0, 'Low': 1, 'Medium': 2, 'High': 3, 'Very High': 4}
            dest_crowd = crowd_hierarchy.get(dest['crowd_level'], 2)
            max_crowd = crowd_hierarchy.get(max_crowd_level, 3)
            if dest_crowd <= max_crowd:
                match_score += (max_crowd - dest_crowd) * 5
            else:
                match_score -= (dest_crowd - max_crowd) * 10
            
            # Activity match factor (increased weight)
            if activities:
                dest_activities = dest.get('activities', [])
                match_count = len(set(activities) & set(dest_activities))
                if match_count > 0:
                    match_score += match_count * 25  # Increased from 15 to 25
                else:
                    match_score -= 30  # Increased penalty for no activity match
            else:
                # If no activities selected, give moderate score
                match_score += 10
            
            # Distance factor (bonus if closer to user)
            if user_location and dest.get('coordinates'):
                distance = self._calculate_distance(
                    user_location['lat'],
                    user_location['lng'],
                    dest['coordinates']['lat'],
                    dest['coordinates']['lng']
                )
                # Bonus for closer destinations (within 500km gets bonus, beyond gets penalty)
                if distance < 500:
                    match_score += (500 - distance) / 50  # Up to 10 points bonus
                elif distance > 2000:
                    match_score -= (distance - 2000) / 500  # Penalty for very far destinations
            
            # Health score bonus
            health_score = dest.get('health_score', 75)
            match_score += (health_score - 75) * 0.3
            
            # Hidden gem bonus
            if dest.get('hidden_gem'):
                match_score += 15  # Increased from 10 to 15
            
            # Normalize score
            match_score = max(0, min(100, round(match_score)))
            
            recommendations.append({
                'destination': dest,
                'match_score': match_score,
                'total_cost': total_cost,
                'reason': self._generate_reason(user_preferences, dest)
            })
            
            seen_destinations.add(dest['id'])
            
            # Stop once we have enough recommendations
            if len(recommendations) >= 20:  # Get more candidates then filter
                break
        
        # Sort by match score
        recommendations.sort(key=lambda x: x['match_score'], reverse=True)
        
        # Return top 3 unique recommendations
        return recommendations[:3]
    
    def _calculate_distance(self, lat1, lon1, lat2, lon2):
        """Calculate distance between two coordinates using Haversine formula"""
        import math
        R = 6371  # Earth's radius in km
        dLat = (lat2 - lat1) * math.pi / 180
        dLon = (lon2 - lon1) * math.pi / 180
        a = (math.sin(dLat/2) * math.sin(dLat/2) +
             math.cos(lat1 * math.pi / 180) * math.cos(lat2 * math.pi / 180) *
             math.sin(dLon/2) * math.sin(dLon/2))
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        return R * c
    
    def _calculate_match_score(self, preferences, dest, total_cost):
        """Calculate how well a destination matches preferences"""
        score = 100
        
        budget = preferences.get('budget', 1000)
        activities = preferences.get('activities', [])
        
        # Budget factor (closer to budget is better)
        budget_ratio = total_cost / budget
        if budget_ratio > 0.9:
            score -= 10
        elif budget_ratio < 0.5:
            score -= 5
        
        # Activity match factor
        if activities:
            dest_activities = dest.get('activities', [])
            match_count = len(set(activities) & set(dest_activities))
            score += match_count * 10
        
        # Health score bonus
        health_score = dest.get('health_score', 75)
        score += (health_score - 75) * 0.2
        
        # Hidden gem bonus
        if dest.get('hidden_gem'):
            score += 15
        
        return min(100, max(0, round(score)))
    
    def _generate_reason(self, preferences, dest):
        """Generate explanation for recommendation"""
        reasons = []
        
        if dest.get('hidden_gem'):
            reasons.append("hidden gem")
        
        if dest.get('health_score', 0) > 85:
            reasons.append("excellent health score")
        
        if dest.get('crowd_level') in ['Low', 'Very Low']:
            reasons.append("less crowded")
        
        if dest.get('safety_score', 0) > 85:
            reasons.append("very safe")
        
        if not reasons:
            reasons.append("matches your preferences")
        
        return f"Recommended because it's a {', '.join(reasons)}"
    
    def get_alternatives(self, destination_id, destinations, budget):
        """Get alternative destinations similar to the given one"""
        original_dest = next((d for d in destinations if d['id'] == destination_id), None)
        if not original_dest:
            return []
        
        alternatives = []
        
        for dest in destinations:
            if dest['id'] == destination_id:
                continue
            
            # Check budget
            total_cost = dest['average_cost_per_day'] * 7
            if total_cost > budget:
                continue
            
            # Calculate similarity
            similarity = self._calculate_similarity(original_dest, dest)
            
            if similarity > 0.3:  # Minimum similarity threshold
                alternatives.append({
                    'destination': dest,
                    'similarity': round(similarity * 100, 1),
                    'total_cost': total_cost,
                    'why_alternative': self._why_alternative(original_dest, dest)
                })
        
        # Sort by similarity
        alternatives.sort(key=lambda x: x['similarity'], reverse=True)
        
        return alternatives[:5]
    
    def _calculate_similarity(self, dest1, dest2):
        """Calculate similarity between two destinations"""
        similarity = 0
        
        # Activity overlap
        activities1 = set(dest1.get('activities', []))
        activities2 = set(dest2.get('activities', []))
        if activities1 and activities2:
            activity_similarity = len(activities1 & activities2) / len(activities1 | activities2)
            similarity += activity_similarity * 0.4
        
        # Cost similarity
        cost_diff = abs(dest1['average_cost_per_day'] - dest2['average_cost_per_day'])
        max_cost = max(dest1['average_cost_per_day'], dest2['average_cost_per_day'])
        cost_similarity = 1 - (cost_diff / max_cost)
        similarity += cost_similarity * 0.3
        
        # Crowd level similarity
        crowd_hierarchy = {'Very Low': 0, 'Low': 1, 'Medium': 2, 'High': 3, 'Very High': 4}
        crowd_diff = abs(crowd_hierarchy.get(dest1['crowd_level'], 2) - crowd_hierarchy.get(dest2['crowd_level'], 2))
        crowd_similarity = 1 - (crowd_diff / 4)
        similarity += crowd_similarity * 0.3
        
        return similarity
    
    def _why_alternative(self, original, alternative):
        """Explain why this is a good alternative"""
        reasons = []
        
        if alternative.get('hidden_gem') and not original.get('hidden_gem'):
            reasons.append("less crowded hidden gem")
        
        if alternative['average_cost_per_day'] < original['average_cost_per_day']:
            reasons.append("more budget-friendly")
        
        if alternative.get('health_score', 0) > original.get('health_score', 0):
            reasons.append("better health score")
        
        if not reasons:
            reasons.append("similar experience")
        
        return f"Good alternative as it's a {', '.join(reasons)}"
    
    def discover_hidden_destinations(self, destinations, limit=3):
        """Discover underrated destinations with good potential"""
        hidden_destinations = [d for d in destinations if d.get('hidden_gem', False)]
        
        # Sort by health score
        hidden_destinations.sort(key=lambda x: x.get('health_score', 75), reverse=True)
        
        return hidden_destinations[:limit]

# Singleton instance
recommendation_engine = RecommendationEngine()
