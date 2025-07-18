# Routing API

A Flask API that exposes the routing optimization functionality using Google OR-Tools.

## API Endpoints

### Health Check
- **GET** `/health`
- Returns the health status of the API

### Solve Routing Problem
- **POST** `/solve`
- **POST** `/solve/json`

Both endpoints accept routing problem data and return the optimized solution.

## Request Format

### For `/solve` endpoint:
```json
{
  "dimensions": [
    {
      "name": "distance",
      "values": [[0, 10, 15, 20], [10, 0, 35, 25], [15, 35, 0, 30], [20, 25, 30, 0]],
      "is_objective": true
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
```

### For `/solve/json` endpoint:
```json
{
  "data": "{\"dimensions\":[...],\"vehicles\":[...],\"search_parameters\":{...}}",
  "data_type": "json"
}
```

## Response Format

```json
{
  "status": "success",
  "result": {
    "data": {
      "objective_value": 80,
      "paths": [["0", "1", "3", "2", "0"]]
    },
    "status": "ROUTING_SUCCESS"
  }
}
```

## Local Development

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the Flask app:
```bash
python app.py
```

The API will be available at `http://localhost:5000`

3. Test the API:
```bash
python test_api.py
```

## Heroku Deployment

The API is deployed to Heroku at: `https://routing-solver-574a799f9a19.herokuapp.com`

### Deploy using the deployment script:
```bash
./deploy.sh
```

This script will:
- Create a temporary directory
- Copy all necessary files
- Initialize git repository
- Deploy to the `routing-solver` Heroku app
- Clean up temporary files

### Manual deployment:
1. Create a new Heroku app:
```bash
heroku create routing-solver
```

2. Add the Heroku Python buildpack:
```bash
heroku buildpacks:set heroku/python
```

3. Deploy to Heroku:
```bash
git add .
git commit -m "Deploy Flask API"
git push heroku master
```

## Testing

### Test the deployed API:
```bash
# Health check
curl https://routing-solver-574a799f9a19.herokuapp.com/health

# Solve routing problem
curl -X POST https://routing-solver-574a799f9a19.herokuapp.com/solve \
  -H "Content-Type: application/json" \
  -d '{
    "dimensions": [{"name": "distance", "values": [[0,10,15,20],[10,0,35,25],[15,35,0,30],[20,25,30,0]], "is_objective": true}],
    "vehicles": [{"start_at": 0, "end_at": 0}],
    "search_parameters": {"first_solution_strategy": "PATH_CHEAPEST_ARC", "local_search_metaheuristic": "GREEDY_DESCENT", "time_limit": {"seconds": 30}}
  }'
```

## Environment Variables

The app will automatically use the `PORT` environment variable provided by Heroku.

## Dependencies

- Flask: Web framework
- Flask-CORS: Cross-origin resource sharing
- OR-Tools: Google's optimization library
- Gunicorn: WSGI HTTP Server for production
- Matplotlib: For plotting solutions (optional) 