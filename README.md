# AI Travel Intelligence System

An intelligent system that predicts tourism trends, identifies destination problems, and helps tourists and tourism authorities make better decisions using machine learning.

## Features

### For Tourists
1. **Smart Recommendations** - Personalized destination suggestions based on budget, activities, season, and crowd preferences
2. **Crowd Prediction** - Predict overcrowding at tourist destinations and suggest less crowded dates
3. **Hidden Destination Discovery** - Identify underrated tourist places with good potential
4. **Safety Alerts** - Display safety alerts, weather risks, and reported travel problems
5. **Interactive Map** - Visualize all destinations on an interactive map

### For Administrators
1. **Tourism Trend Prediction** - Predict which tourist destinations will become popular in coming weeks/months
2. **Sentiment Analysis** - Analyze reviews to understand tourist satisfaction and identify common complaints
3. **Fake Review Detection** - Identify suspicious or potentially fake tourist reviews
4. **Tourism Health Score** - Comprehensive scoring based on cleanliness, safety, tourist satisfaction, and crowd management
5. **Destination Problems** - Identify tourism-related problems across destinations

## Technology Stack

- **Backend**: Flask (Python)
- **Machine Learning**: scikit-learn, TextBlob, NLTK
- **Frontend**: Bootstrap 5, Chart.js, Leaflet.js
- **Data**: Pandas, NumPy

## Installation

1. Install Python 3.8 or higher

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Download NLTK data:
```bash
python -m textblob.download_corpora
```

4. Set `TAVILY_API_KEY` in your local `.env` file (see `.env.example`). The `.env` file is excluded by `.gitignore`.

## Running the Application

1. Start the Flask server:
```bash
python app.py
```

2. Open your browser and navigate to:
   - Home Page: http://localhost:5000
   - Tourist Dashboard: http://localhost:5000/tourist
   - Admin Dashboard: http://localhost:5000/admin

## API Endpoints

### Tourist Routes
- `GET /tourist/destinations` - Get all destinations
- `GET /tourist/destinations/<id>` - Get specific destination
- `POST /tourist/recommend` - Get personalized recommendations
- `POST /tourist/alternatives/<id>` - Get alternative destinations
- `GET /tourist/hidden-destinations` - Get hidden gems
- `GET /tourist/crowd-prediction/<id>` - Get crowd prediction
- `GET /tourist/best-dates/<id>` - Get best dates to visit
- `GET /tourist/reviews/<id>` - Get reviews for destination
- `GET /tourist/destination-alerts/<id>` - Get cached, recent closure, access, road, and weather-disruption reports

### Admin Routes
- `GET /admin/dashboard` - Get dashboard statistics
- `GET /admin/trend-prediction/<id>` - Get trend prediction
- `GET /admin/sentiment-analysis/<id>` - Get sentiment analysis
- `GET /admin/fake-review-detection/<id>` - Detect fake reviews
- `GET /admin/health-score/<id>` - Get health score
- `GET /admin/all-health-scores` - Get all health scores
- `GET /admin/safety-alerts` - Get safety alerts
- `GET /admin/destination-problems` - Get destination problems

### ML Routes
- `POST /api/predict-trends` - Predict trends for multiple destinations
- `POST /api/predict-crowds` - Predict crowds for multiple destinations
- `POST /api/analyze-sentiment` - Analyze sentiment
- `POST /api/detect-fake-reviews` - Detect fake reviews
- `POST /api/calculate-health-scores` - Calculate health scores
- `POST /api/smart-recommendations` - Get smart recommendations

## Machine Learning Models

### Trend Predictor
Uses polynomial regression with LinearRegression to predict future tourism trends based on historical visitor data.

### Crowd Predictor
Uses RandomForest-based approach with seasonal and temporal factors to predict crowd levels at destinations.

### Sentiment Analyzer
Uses TextBlob for sentiment analysis of tourist reviews, extracting common complaints and satisfaction metrics.

### Fake Review Detector
Analyzes review patterns, username characteristics, and content to identify potentially fake or suspicious reviews.

### Health Score Calculator
Computes a comprehensive health score based on safety, cleanliness, tourist satisfaction, and crowd management factors.

### Recommendation Engine
Provides personalized recommendations using a multi-factor scoring system considering budget, activities, season, and crowd preferences.

## Project Structure

```
tour/
├── app.py                      # Main Flask application
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables
├── data/
│   └── destinations.py         # Destination and review data
├── models/
│   ├── trend_predictor.py      # Tourism trend prediction
│   ├── crowd_predictor.py      # Crowd level prediction
│   ├── sentiment_analyzer.py   # Sentiment analysis
│   ├── fake_review_detector.py # Fake review detection
│   ├── health_score_calculator.py # Health score calculation
│   └── recommendation_engine.py # Smart recommendations
├── routes/
│   ├── tourist_routes.py       # Tourist-facing routes
│   ├── admin_routes.py         # Admin-facing routes
│   └── ml_routes.py            # ML API routes
├── templates/
│   ├── index.html              # Landing page
│   ├── tourist_dashboard.html   # Tourist dashboard
│   └── admin_dashboard.html    # Admin dashboard
└── static/
    ├── css/                    # Custom CSS
    └── js/                     # Custom JavaScript
```

## Features in Detail

### Tourism Trend Prediction
- Predicts future visitor numbers using historical data
- Identifies rising, stable, or declining trends
- Uses polynomial regression for accurate predictions

### Crowd Prediction
- Predicts crowd levels based on season, day of week, and holidays
- Suggests optimal dates to visit for less crowded experience
- Considers destination popularity trends

### Hidden Destination Discovery
- Identifies underrated destinations with high potential
- Highlights hidden gems that receive less attention
- Provides alternatives to popular overcrowded spots

### Sentiment Analysis
- Analyzes review sentiment (positive, negative, neutral)
- Identifies common complaints from tourists
- Provides satisfaction metrics

### Fake Review Detection
- Detects suspicious review patterns
- Identifies potentially fake reviews
- Analyzes username characteristics and content

### Safety Alerts
- Displays safety scores for destinations
- Shows weather risks and travel warnings
- Highlights destinations with safety concerns

### Tourism Health Score
- Comprehensive scoring (0-100) for each destination
- Based on safety, cleanliness, satisfaction, and crowd management
- Provides recommendations for improvement

## License

This project is for educational purposes.
