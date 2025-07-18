#!/bin/bash

# Deploy Flask API to Heroku
echo "🚀 Deploying Flask Routing API to Heroku..."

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

# Hardcoded app name for Flask routing API
APP_NAME="routing-solver"
REMOTE_NAME="heroku-routing-solver"

echo "Using app: $APP_NAME"

# Check if app exists
if ! heroku apps:info --app "$APP_NAME" &> /dev/null; then
    echo "Creating new Heroku app: $APP_NAME"
    heroku create "$APP_NAME"
else
    echo "Using existing app: $APP_NAME"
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

# Add Heroku remote with app-specific name
echo "Adding Heroku remote '$REMOTE_NAME' for app '$APP_NAME'..."
heroku git:remote -a "$APP_NAME" -r "$REMOTE_NAME"

# Deploy
echo "Deploying to Heroku app '$APP_NAME'..."
git push "$REMOTE_NAME" master --force

# Clean up
cd -
rm -rf "$TEMP_DIR"

echo "✅ Deployment complete!"
echo "Your API is available at: https://$APP_NAME.herokuapp.com"
echo ""
echo "Test the API:"
echo "  curl https://$APP_NAME.herokuapp.com/health" 