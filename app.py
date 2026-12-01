from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# Import routes
from routes.tourist_routes import tourist_bp
from routes.admin_routes import admin_bp
from routes.ml_routes import ml_bp

# Register blueprints
app.register_blueprint(tourist_bp, url_prefix='/tourist')
app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(ml_bp, url_prefix='/api')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/tourist')
def tourist_dashboard():
    return render_template('tourist_dashboard.html')

@app.route('/admin')
def admin_dashboard():
    return render_template('admin_dashboard.html')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
