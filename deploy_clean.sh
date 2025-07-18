#!/bin/bash

# Deploy Flask API to Heroku (Clean approach)
echo "🚀 Deploying Flask Routing API to Heroku (Clean approach)..."

# Check if Heroku CLI is installed
if ! command -v heroku &> /dev/null; then
    echo "❌ Heroku CLI is not installed. Please install it first:"
    echo "   https://devcenter.heroku.com/articles/heroku-cli"
    exit 1
fi

# Check if we're logged into Heroku
if ! heroku auth:whoami &> /dev/null; then
    echo "❌ Not logged into Heroku. Please run:"
    echo "   heroku login"
    exit 1
fi

# Get app name from command line or prompt user
APP_NAME=${1:-""}
if [ -z "$APP_NAME" ]; then
    echo "Enter your Heroku app name (or press Enter to create a new one):"
    read APP_NAME
fi

# Create app if it doesn't exist
if [ -z "$APP_NAME" ]; then
    echo "Creating new Heroku app..."
    APP_NAME=$(heroku create --json | python3 -c "import sys, json; print(json.load(sys.stdin)['name'])")
    echo "Created app: $APP_NAME"
else
    # Check if app exists
    if ! heroku apps:info --app "$APP_NAME" &> /dev/null; then
        echo "Creating new Heroku app: $APP_NAME"
        heroku create "$APP_NAME"
    else
        echo "Using existing app: $APP_NAME"
    fi
fi

# Set buildpack
echo "Setting Python buildpack..."
heroku buildpacks:set heroku/python --app "$APP_NAME"

# Create temporary directory for deployment
TEMP_DIR=$(mktemp -d)
echo "Creating temporary deployment directory: $TEMP_DIR"

# Copy Flask API files to temp directory
cp -r . "$TEMP_DIR/"
cp -r ../lib "$TEMP_DIR/"

# Navigate to temp directory
cd "$TEMP_DIR"

# Initialize git repository
git init
git add .
git commit -m "Deploy Flask Routing API"

# Add Heroku remote
heroku git:remote -a "$APP_NAME"

# Deploy
echo "Deploying to Heroku..."
git push heroku master --force

# Clean up
cd -
rm -rf "$TEMP_DIR"

# Open the app
echo "Opening app in browser..."
heroku open --app "$APP_NAME"

echo "✅ Deployment complete!"
echo "Your API is available at: https://$APP_NAME.herokuapp.com"
echo ""
echo "Test the API:"
echo "  curl https://$APP_NAME.herokuapp.com/health" 