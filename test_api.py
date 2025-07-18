import requests
import json

# Sample routing data for testing
sample_data = {
    "dimensions": [
        {
            "name": "distance",
            "values": [
                [0, 10, 15, 20],
                [10, 0, 35, 25],
                [15, 35, 0, 30],
                [20, 25, 30, 0]
            ],
            "is_objective": True
        }
    ],
    "vehicles": [
        {
            "start_at": 0,
            "end_at": 0
        }
    ],
    "search_parameters": {
        "first_solution_strategy": "PATH_CHEAPEST_ARC",
        "local_search_metaheuristic": "GREEDY_DESCENT",
        "time_limit": {
            "seconds": 30
        }
    }
}

def test_health_endpoint():
    """Test the health check endpoint"""
    try:
        response = requests.get('http://localhost:5000/health')
        print(f"Health check status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except requests.exceptions.ConnectionError:
        print("Could not connect to the API. Make sure it's running on localhost:5000")
        return False

def test_solve_endpoint():
    """Test the solve endpoint"""
    try:
        response = requests.post(
            'http://localhost:5000/solve',
            json=sample_data
        )
        print(f"Solve endpoint status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print("Success! Routing solution found.")
            print(f"Routes: {result['result'].get('routes', [])}")
        else:
            print(f"Error: {response.text}")
        return response.status_code == 200
    except requests.exceptions.ConnectionError:
        print("Could not connect to the API. Make sure it's running on localhost:5000")
        return False

def test_solve_json_endpoint():
    """Test the solve/json endpoint"""
    try:
        json_string = json.dumps(sample_data)
        response = requests.post(
            'http://localhost:5000/solve/json',
            json={
                "data": json_string,
                "data_type": "json"
            }
        )
        print(f"Solve JSON endpoint status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print("Success! Routing solution found.")
            print(f"Routes: {result['result'].get('routes', [])}")
        else:
            print(f"Error: {response.text}")
        return response.status_code == 200
    except requests.exceptions.ConnectionError:
        print("Could not connect to the API. Make sure it's running on localhost:5000")
        return False

if __name__ == "__main__":
    print("Testing Flask Routing API...")
    print("=" * 40)
    
    health_ok = test_health_endpoint()
    print()
    
    if health_ok:
        solve_ok = test_solve_endpoint()
        print()
        
        solve_json_ok = test_solve_json_endpoint()
        print()
        
        if solve_ok and solve_json_ok:
            print("✅ All tests passed!")
        else:
            print("❌ Some tests failed!")
    else:
        print("❌ Health check failed!") 