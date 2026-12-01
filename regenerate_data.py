import pandas as pd
import random

# Load CSV
df = pd.read_csv('data/EaseGo_India_Destinations_Catalog.csv')

# State coordinates
STATE_COORDS = {
    'Andhra Pradesh': (15.9129, 79.7400),
    'Arunachal Pradesh': (28.2180, 94.7278),
    'Assam': (26.2006, 92.9376),
    'Bihar': (25.0961, 85.3131),
    'Chhattisgarh': (21.2787, 81.8661),
    'Goa': (15.2993, 74.1240),
    'Gujarat': (22.2587, 71.1924),
    'Haryana': (29.0588, 76.0856),
    'Himachal Pradesh': (31.1048, 77.1734),
    'Jharkhand': (23.6102, 85.2799),
    'Karnataka': (15.3173, 75.7139),
    'Kerala': (10.8505, 76.2711),
    'Madhya Pradesh': (23.4733, 77.9479),
    'Maharashtra': (19.6013, 75.5514),
    'Manipur': (24.6637, 93.9063),
    'Meghalaya': (25.4670, 91.3662),
    'Mizoram': (23.1645, 92.9376),
    'Nagaland': (26.1584, 94.5624),
    'Odisha': (20.9517, 85.0985),
    'Punjab': (31.1471, 75.3412),
    'Rajasthan': (27.0238, 74.2179),
    'Sikkim': (27.5330, 88.5122),
    'Tamil Nadu': (11.1271, 78.6569),
    'Telangana': (17.9689, 79.5941),
    'Tripura': (23.9408, 91.9882),
    'Uttar Pradesh': (26.8467, 80.9462),
    'Uttarakhand': (30.0668, 79.0193),
    'West Bengal': (22.9868, 87.8550),
    'Delhi': (28.7041, 77.1025),
    'Jammu and Kashmir': (33.7782, 76.5762),
    'Ladakh': (34.1526, 77.5770)
}

# Image keywords by destination type
TYPE_IMAGES = {
    'Hill Station': 'mountains,hill',
    'Beach': 'beach,ocean',
    'Heritage': 'ancient,temple',
    'Wildlife': 'wildlife,nature',
    'Sightseeing': 'landscape,scenery',
    'Nature': 'forest,nature',
    'Waterfall': 'waterfall',
    'Lake': 'lake,water',
    'Island': 'island',
    'Spiritual': 'temple,spiritual',
    'Temple': 'temple,india'
}

# Activity mapping
CAT_TO_ACT = {
    'hill station': ['Hiking', 'Scenery', 'Photography', 'Nature'],
    'beach': ['Beach', 'Swimming', 'Water Sports', 'Photography'],
    'heritage': ['Sightseeing', 'History', 'Photography', 'Culture'],
    'wildlife': ['Wildlife', 'Photography', 'Nature', 'Safari'],
    'sightseeing': ['Sightseeing', 'Photography', 'Culture'],
    'nature': ['Nature', 'Photography', 'Hiking', 'Wildlife'],
    'waterfall': ['Photography', 'Nature', 'Hiking'],
    'lake': ['Boating', 'Photography', 'Nature'],
    'island': ['Beach', 'Nature', 'Photography', 'Adventure'],
    'spiritual': ['Culture', 'Sightseeing', 'Photography'],
    'temple': ['Culture', 'Sightseeing', 'Photography', 'History']
}

# Generate destinations
destinations = []
for _, row in df.iterrows():
    state = row.get('state_or_ut', 'India')
    base_lat, base_lng = STATE_COORDS.get(state, (20.5937, 78.9629))
    lat = round(base_lat + random.uniform(-2, 2), 4)
    lng = round(base_lng + random.uniform(-2, 2), 4)
    
    dest_type = row.get('destination_type', 'Sightseeing')
    categories = str(row.get('categories', ''))
    
    # Get image based on type
    keywords = TYPE_IMAGES.get(dest_type, 'landscape')
    image_url = f'https://source.unsplash.com/800x600/?{keywords}&sig={random.randint(1, 1000)}'
    
    cost_range = (50, 150)
    avg_cost = random.randint(cost_range[0], cost_range[1])
    
    cat_list = [c.strip().lower() for c in categories.split('|')]
    activities = []
    for cat in cat_list:
        if cat in CAT_TO_ACT:
            activities.extend(CAT_TO_ACT[cat])
    if not activities:
        activities = ['Sightseeing', 'Photography']
    activities = list(set(activities))
    
    popular = ['Taj Mahal', 'Jaipur', 'Goa', 'Kerala', 'Varanasi', 'Mumbai', 'Delhi']
    name = row.get('name', '')
    if any(p in name for p in popular):
        crowd = 'High'
    elif row.get('hidden_gem', False):
        crowd = 'Low'
    else:
        crowd = random.choice(['Low', 'Medium', 'High'])
    
    safety = random.randint(70, 95)
    clean = random.randint(65, 90)
    satisfaction = random.randint(70, 92)
    health = int((safety * 0.3 + clean * 0.25 + satisfaction * 0.25 + (100 if crowd == 'Low' else 70) * 0.2))
    
    if row.get('hidden_gem', False):
        trend = 'Emerging'
    elif crowd == 'High':
        trend = random.choice(['Stable', 'Rising'])
    else:
        trend = random.choice(['Stable', 'Rising', 'Emerging'])
    
    weather = []
    if dest_type == 'Hill Station':
        weather.append('Landslides')
    elif dest_type == 'Beach':
        weather.append('Cyclones')
    elif dest_type == 'Wildlife':
        weather.append('Extreme Weather')
    if not weather:
        weather = ['None']
    
    dest = {
        'id': int(row['id']),
        'name': row['name'],
        'country': row.get('country', 'India'),
        'state': state,
        'district': str(row.get('district', '')) if pd.notna(row.get('district')) else '',
        'city_or_region': str(row.get('city_or_region', '')) if pd.notna(row.get('city_or_region')) else '',
        'coordinates': {'lat': lat, 'lng': lng},
        'description': f'{dest_type} in {state}, India',
        'destination_type': dest_type,
        'categories': categories,
        'image': image_url,
        'average_cost_per_day': avg_cost,
        'best_season': ['Winter', 'Spring'],
        'activities': activities,
        'crowd_level': crowd,
        'safety_score': safety,
        'cleanliness_score': clean,
        'tourist_satisfaction': satisfaction,
        'hidden_gem': bool(row.get('hidden_gem', False)),
        'popularity_trend': trend,
        'weather_risks': weather,
        'health_score': health
    }
    destinations.append(dest)

# Write to file
with open('data/destinations.py', 'w', encoding='utf-8') as f:
    f.write('# Indian Destinations Data\n\n')
    f.write('DESTINATIONS = [\n')
    for dest in destinations:
        f.write(f'    {dest},\n')
    f.write(']\n\n')
    
    # Generate reviews
    f.write('# Sample Reviews\n')
    f.write('REVIEWS = [\n')
    for i in range(min(50, len(destinations))):
        dest_id = destinations[i]['id']
        for j in range(3):
            f.write(f'''    {{
        "id": {i*3+j+1},
        "destination_id": {dest_id},
        "user": "User{i}{j}",
        "rating": {random.randint(3, 5)},
        "text": "Great place to visit!",
        "date": "2024-01-15",
        "verified": {random.choice([True, False])},
        "helpful_count": {random.randint(0, 50)}
    }},\n''')
    f.write(']\n\n')
    
    # Generate historical data
    f.write('# Historical Data for Trend Prediction\n')
    f.write('HISTORICAL_DATA = {\n')
    for i in range(min(20, len(destinations))):
        dest_id = destinations[i]['id']
        base = random.randint(50000, 500000)
        monthly = [int(base * random.uniform(0.8, 1.2)) for _ in range(12)]
        yearly = [round(random.uniform(0.02, 0.15), 2) for _ in range(6)]
        f.write(f'    {dest_id}: {{\n')
        f.write(f'        "monthly_visitors": {monthly},\n')
        f.write(f'        "yearly_growth": {yearly}\n')
        f.write(f'    }},\n')
    f.write('}\n')

print('File generated successfully with images')
