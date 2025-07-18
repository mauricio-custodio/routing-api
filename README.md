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
  "data": {
    "dimensions": [...],
    "vehicles": [...],
    "pickups_deliveries": [...],
    "search_parameters": {...}
  },
  "data_type": "object"
}
```

### For `/solve/json` endpoint:
```json
{
  "data": "{\"dimensions\":[...],\"vehicles\":[...]}",
  "data_type": "json"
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

## Heroku Deployment

1. Create a new Heroku app:
```bash
heroku create your-app-name
```

2. Add the Heroku Python buildpack:
```bash
heroku buildpacks:set heroku/python
```

3. Deploy to Heroku:
```bash
git add .
git commit -m "Initial Flask API deployment"
git push heroku main
```

4. Open the app:
```bash
heroku open
```

## Environment Variables

The app will automatically use the `PORT` environment variable provided by Heroku.

## Dependencies

- Flask: Web framework
- Flask-CORS: Cross-origin resource sharing
- OR-Tools: Google's optimization library
- Gunicorn: WSGI HTTP Server for production 