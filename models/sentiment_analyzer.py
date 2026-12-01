from textblob import TextBlob
import re
from collections import Counter

class SentimentAnalyzer:
    """Analyze sentiment of tourist reviews"""
    
    def __init__(self):
        self.common_complaints = {
            'crowded': ['crowded', 'too many people', 'overcrowded', 'busy', 'packed', 'lines', 'queue'],
            'expensive': ['expensive', 'pricey', 'costly', 'overpriced', 'rip-off', 'too expensive'],
            'dirty': ['dirty', 'unclean', 'filthy', 'trash', 'garbage', 'messy', 'unsanitary'],
            'rude': ['rude', 'unfriendly', 'impolite', 'bad service', 'poor service'],
            'weather': ['hot', 'cold', 'rain', 'bad weather', 'too hot', 'too cold'],
            'scam': ['scam', 'tourist trap', 'rip off', 'cheated', 'overcharged']
        }
    
    def analyze_sentiment(self, text):
        """Analyze sentiment of a single review"""
        blob = TextBlob(text)
        polarity = blob.sentiment.polarity
        subjectivity = blob.sentiment.subjectivity
        
        # Classify sentiment
        if polarity > 0.5:
            sentiment = "Very Positive"
        elif polarity > 0.1:
            sentiment = "Positive"
        elif polarity > -0.1:
            sentiment = "Neutral"
        elif polarity > -0.5:
            sentiment = "Negative"
        else:
            sentiment = "Very Negative"
        
        return {
            'polarity': polarity,
            'subjectivity': subjectivity,
            'sentiment': sentiment
        }
    
    def analyze_reviews(self, reviews):
        """Analyze multiple reviews and return aggregate statistics"""
        if not reviews:
            return {
                'average_sentiment': 'Neutral',
                'average_polarity': 0,
                'positive_percentage': 0,
                'negative_percentage': 0,
                'common_complaints': [],
                'sentiment_distribution': {}
            }
        
        sentiments = []
        polarities = []
        all_complaints = []
        
        for review in reviews:
            text = review.get('text', '')
            result = self.analyze_sentiment(text)
            sentiments.append(result['sentiment'])
            polarities.append(result['polarity'])
            
            # Extract complaints
            complaints = self.extract_complaints(text)
            all_complaints.extend(complaints)
        
        # Calculate statistics
        avg_polarity = sum(polarities) / len(polarities)
        
        positive_count = sum(1 for s in sentiments if s in ['Positive', 'Very Positive'])
        negative_count = sum(1 for s in sentiments if s in ['Negative', 'Very Negative'])
        
        sentiment_dist = Counter(sentiments)
        
        # Find common complaints
        complaint_counter = Counter(all_complaints)
        top_complaints = complaint_counter.most_common(5)
        
        return {
            'average_sentiment': self._polarity_to_sentiment(avg_polarity),
            'average_polarity': round(avg_polarity, 3),
            'positive_percentage': round((positive_count / len(sentiments)) * 100, 1),
            'negative_percentage': round((negative_count / len(sentiments)) * 100, 1),
            'common_complaints': [{'issue': c, 'count': count} for c, count in top_complaints],
            'sentiment_distribution': dict(sentiment_dist)
        }
    
    def extract_complaints(self, text):
        """Extract common complaints from review text"""
        text_lower = text.lower()
        complaints = []
        
        for category, keywords in self.common_complaints.items():
            for keyword in keywords:
                if keyword in text_lower:
                    complaints.append(category)
                    break  # Only add each category once per review
        
        return complaints
    
    def _polarity_to_sentiment(self, polarity):
        """Convert polarity score to sentiment label"""
        if polarity > 0.5:
            return "Very Positive"
        elif polarity > 0.1:
            return "Positive"
        elif polarity > -0.1:
            return "Neutral"
        elif polarity > -0.5:
            return "Negative"
        else:
            return "Very Negative"

# Singleton instance
sentiment_analyzer = SentimentAnalyzer()
