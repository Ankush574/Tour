import re
from textblob import TextBlob
from collections import Counter

class FakeReviewDetector:
    """Detect potentially fake or suspicious reviews"""
    
    def __init__(self):
        # Suspicious patterns
        self.suspicious_patterns = [
            r'!!!{3,}',  # Multiple exclamation marks
            r'\.{5,}',   # Multiple dots
            r'[A-Z]{5,}',  # All caps words
            r'(best|worst|amazing|terrible)\s+(best|worst|amazing|terrible)',  # Repetitive superlatives
            r'(must|go|visit)\s+(must|go|visit)',  # Repetitive commands
        ]
        
        # Generic phrases often used in fake reviews
        self.generic_phrases = [
            'best place ever',
            'must visit',
            'highly recommend',
            'amazing experience',
            'incredible place',
            'absolutely beautiful',
            'worst experience',
            'never coming back'
        ]
        
        # Suspicious username patterns
        self.username_patterns = [
            r'\d{3,}$',  # Ends with multiple digits
            r'^[a-z]+\d+$',  # Lowercase letters followed by digits
            r'(user|customer|guest)\d+',  # Generic usernames
        ]
    
    def detect_fake_review(self, review):
        """Detect if a single review is potentially fake"""
        text = review.get('text', '')
        username = review.get('user', '')
        rating = review.get('rating', 0)
        verified = review.get('verified', False)
        helpful_count = review.get('helpful_count', 0)
        
        suspicious_indicators = []
        risk_score = 0
        
        # Check for suspicious patterns in text
        for pattern in self.suspicious_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                suspicious_indicators.append('Suspicious punctuation pattern')
                risk_score += 15
        
        # Check for excessive superlatives
        superlative_count = len(re.findall(r'(best|worst|amazing|terrible|incredible|awesome|horrible)', text, re.IGNORECASE))
        if superlative_count > 3:
            suspicious_indicators.append('Excessive superlatives')
            risk_score += 10
        
        # Check for generic phrases
        generic_count = sum(1 for phrase in self.generic_phrases if phrase.lower() in text.lower())
        if generic_count > 2:
            suspicious_indicators.append('Generic phrases')
            risk_score += 10
        
        # Check text length (very short reviews are suspicious)
        if len(text.split()) < 5:
            suspicious_indicators.append('Very short review')
            risk_score += 15
        
        # Check for extreme rating without explanation
        if rating in [1, 5] and len(text.split()) < 10:
            suspicious_indicators.append(('Extreme rating without explanation'))
            risk_score += 20
        
        # Check username patterns
        for pattern in self.username_patterns:
            if re.search(pattern, username, re.IGNORECASE):
                suspicious_indicators.append('Suspicious username pattern')
                risk_score += 10
                break
        
        # Check verification status
        if not verified:
            suspicious_indicators.append('Unverified reviewer')
            risk_score += 15
        
        # Check helpful count (fake reviews often have 0 helpful votes)
        if helpful_count == 0:
            suspicious_indicators.append('No helpful votes')
            risk_score += 5
        
        # Check for repetition in text
        words = text.lower().split()
        word_counter = Counter(words)
        if word_counter.most_common(1)[0][1] > 3:  # Any word repeated more than 3 times
            suspicious_indicators.append('Repetitive text')
            risk_score += 15
        
        # Normalize risk score
        risk_score = min(100, risk_score)
        
        # Determine risk level
        if risk_score >= 60:
            risk_level = "High"
        elif risk_score >= 40:
            risk_level = "Medium"
        elif risk_score >= 20:
            risk_level = "Low"
        else:
            risk_level = "Very Low"
        
        return {
            'is_suspicious': risk_score >= 40,
            'risk_score': risk_score,
            'risk_level': risk_level,
            'indicators': suspicious_indicators
        }
    
    def analyze_reviews_batch(self, reviews):
        """Analyze a batch of reviews for fake reviews"""
        results = []
        fake_count = 0
        
        for review in reviews:
            result = self.detect_fake_review(review)
            result['review_id'] = review.get('id')
            results.append(result)
            
            if result['is_suspicious']:
                fake_count += 1
        
        return {
            'total_reviews': len(reviews),
            'suspicious_count': fake_count,
            'suspicious_percentage': round((fake_count / len(reviews)) * 100, 1) if reviews else 0,
            'reviews': results
        }

# Singleton instance
fake_review_detector = FakeReviewDetector()
