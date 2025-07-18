from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
import os

# Import the routing module directly
from routing import solve_routing

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "message": "Routing API is running"})

@app.route('/solve', methods=['POST'])
def solve():
    """
    Solve routing problem endpoint
    
    Expected JSON payload:
    {
        "dimensions": [...],
        "vehicles": [...],
        "search_parameters": {...}
    }
    """
    try:
        # Get JSON data from request
        request_data = request.get_json()
        
        if not request_data:
            return jsonify({"error": "No JSON data provided"}), 400
        
        # Solve the routing problem with entire request data
        result = solve_routing(request_data, 'object')
        
        return jsonify({
            "status": "success",
            "result": result
        })
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500

@app.route('/solve/json', methods=['POST'])
def solve_json():
    """
    Solve routing problem endpoint that accepts JSON string data
    
    Expected JSON payload:
    {
        "data": "json_string_here",
        "data_type": "json"
    }
    """
    try:
        # Get JSON data from request
        request_data = request.get_json()
        
        if not request_data:
            return jsonify({"error": "No JSON data provided"}), 400
        
        # Extract the routing data
        data = request_data.get('data')
        if not data:
            return jsonify({"error": "No 'data' field provided"}), 400
        
        # Convert string to bytes if needed
        if isinstance(data, str):
            data = data.encode('utf-8')
        
        # Solve the routing problem
        result = solve_routing(data, 'json')
        
        return jsonify({
            "status": "success",
            "result": result
        })
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500

if __name__ == '__main__':
    # Get port from environment variable (for Heroku)
    port = int(os.environ.get('PORT', 5000))
    
    # Run the app
    app.run(host='0.0.0.0', port=port, debug=False) 