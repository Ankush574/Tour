class HealthScoreCalculator:
    """Calculate tourism health score for destinations"""
    
    def __init__(self):
        # Weights for different factors
        self.weights = {
            'safety': 0.30,
            'cleanliness': 0.25,
            'tourist_satisfaction': 0.25,
            'crowd_management': 0.20
        }
    
    def calculate_health_score(self, destination_data, sentiment_data=None):
        """Calculate overall health score for a destination"""
        
        # Get individual scores
        safety_score = destination_data.get('safety_score', 75)
        cleanliness_score = destination_data.get('cleanliness_score', 75)
        tourist_satisfaction = destination_data.get('tourist_satisfaction', 75)
        
        # Calculate crowd management score based on crowd level
        crowd_level = destination_data.get('crowd_level', 'Medium')
        crowd_management_score = self._calculate_crowd_management_score(crowd_level)
        
        # Adjust based on sentiment analysis if available
        if sentiment_data:
            avg_polarity = sentiment_data.get('average_polarity', 0)
            # Adjust satisfaction based on sentiment
            tourist_satisfaction = max(0, min(100, tourist_satisfaction + (avg_polarity * 10)))
        
        # Calculate weighted score
        health_score = (
            safety_score * self.weights['safety'] +
            cleanliness_score * self.weights['cleanliness'] +
            tourist_satisfaction * self.weights['tourist_satisfaction'] +
            crowd_management_score * self.weights['crowd_management']
        )
        
        # Round to integer
        health_score = round(health_score)
        
        # Determine health category
        if health_score >= 90:
            category = "Excellent"
        elif health_score >= 80:
            category = "Very Good"
        elif health_score >= 70:
            category = "Good"
        elif health_score >= 60:
            category = "Fair"
        elif health_score >= 50:
            category = "Poor"
        else:
            category = "Very Poor"
        
        return {
            'health_score': health_score,
            'category': category,
            'breakdown': {
                'safety': safety_score,
                'cleanliness': cleanliness_score,
                'tourist_satisfaction': round(tourist_satisfaction),
                'crowd_management': crowd_management_score
            },
            'recommendations': self._generate_recommendations(
                safety_score, cleanliness_score, tourist_satisfaction, crowd_management_score
            )
        }
    
    def _calculate_crowd_management_score(self, crowd_level):
        """Calculate crowd management score based on crowd level"""
        crowd_scores = {
            'Very Low': 95,
            'Low': 90,
            'Medium': 75,
            'High': 60,
            'Very High': 40
        }
        return crowd_scores.get(crowd_level, 75)
    
    def _generate_recommendations(self, safety, cleanliness, satisfaction, crowd):
        """Generate recommendations based on score breakdown"""
        recommendations = []
        
        if safety < 70:
            recommendations.append("Improve safety measures and security")
        if cleanliness < 70:
            recommendations.append("Enhance cleanliness and waste management")
        if satisfaction < 70:
            recommendations.append("Address tourist complaints and improve services")
        if crowd < 70:
            recommendations.append("Implement crowd control measures")
        
        if not recommendations:
            recommendations.append("Maintain current excellent standards")
        
        return recommendations

# Singleton instance
health_score_calculator = HealthScoreCalculator()
