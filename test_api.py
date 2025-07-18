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

def test_health_endpoint(base_url='http://localhost:5000'):
    """Test the health check endpoint"""
    try:
        response = requests.get(f'{base_url}/health')
        print(f"Health check status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except requests.exceptions.ConnectionError:
        print(f"Could not connect to the API at {base_url}. Make sure it's running.")
        return False

def test_solve_endpoint(base_url='http://localhost:5000'):
    """Test the solve endpoint"""
    try:
        response = requests.post(
            f'{base_url}/solve',
            json=sample_data
        )
        print(f"Solve endpoint status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print("Success! Routing solution found.")
            print(f"Routes: {result['result'].get('data', {}).get('paths', [])}")
        else:
            print(f"Error: {response.text}")
        return response.status_code == 200
    except requests.exceptions.ConnectionError:
        print(f"Could not connect to the API at {base_url}. Make sure it's running.")
        return False

def test_solve_json_endpoint(base_url='http://localhost:5000'):
    """Test the solve/json endpoint"""
    try:
        json_string = json.dumps(sample_data)
        response = requests.post(
            f'{base_url}/solve/json',
            json={
                "data": json_string,
                "data_type": "json"
            }
        )
        print(f"Solve JSON endpoint status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print("Success! Routing solution found.")
            print(f"Routes: {result['result'].get('data', {}).get('paths', [])}")
        else:
            print(f"Error: {response.text}")
        return response.status_code == 200
    except requests.exceptions.ConnectionError:
        print(f"Could not connect to the API at {base_url}. Make sure it's running.")
        return False

def test_deployed_api():
    """Test the deployed Heroku API"""
    base_url = 'https://routing-solver-574a799f9a19.herokuapp.com'
    print(f"Testing deployed API at {base_url}")
    print("=" * 50)
    
    health_ok = test_health_endpoint(base_url)
    print()
    
    if health_ok:
        solve_ok = test_solve_endpoint(base_url)
        print()
        
        solve_json_ok = test_solve_json_endpoint(base_url)
        print()
        
        if solve_ok and solve_json_ok:
            print("✅ All deployed API tests passed!")
            return True
        else:
            print("❌ Some deployed API tests failed!")
            return False
    else:
        print("❌ Deployed API health check failed!")
        return False

if __name__ == "__main__":
    print("Testing Flask Routing API...")
    print("=" * 40)
    
    # Test local API
    print("Testing LOCAL API:")
    health_ok = test_health_endpoint()
    print()
    
    if health_ok:
        solve_ok = test_solve_endpoint()
        print()
        
        solve_json_ok = test_solve_json_endpoint()
        print()
        
        if solve_ok and solve_json_ok:
            print("✅ All local tests passed!")
        else:
            print("❌ Some local tests failed!")
    else:
        print("❌ Local health check failed!")
    
    print("\n" + "=" * 40)
    
    # Test deployed API
    test_deployed_api() 