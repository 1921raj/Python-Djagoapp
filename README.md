# Fuel Optimizer API

## Project Description
Fuel Optimizer is a Django-based RESTful API service designed to help plan optimized fuel stops along a driving route within the USA. The service calculates the best route and suggests ideal truckstop fuel stops to minimize total fuel cost while considering vehicle fuel efficiency and range.

The project includes data import capabilities for truckstops fuel prices and locations, leveraging geocoding services with retry logic and routing algorithms to provide comprehensive fuel planning.

## Features
- Plan fuel stops along a driving route between two US addresses.
- Optimize fuel stops based on truckstop locations, fuel prices, vehicle MPG, and max fuel range.
- Import truckstop data from CSV files with automated geocoding including retry and backoff on failures.
- Enhanced error handling with meaningful messages guiding user actions.
- RESTful API built with Django REST Framework.

## Installation

### Prerequisites
- Python 3.8 or later
- pip (Python package installer)

### Setup
1. Clone the repository or copy project files to your development environment.
2. (Optional but recommended) Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate      # Windows
   source .venv/bin/activate    # macOS/Linux
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Apply migrations to set up the database schema:
   ```bash
   python manage.py migrate
   ```

## Usage

### Import Truckstop Data
Populate the database with truckstop data from a CSV file. The CSV path must be specified and can be any valid path.

Example using a CSV file included in this project (make sure the file exists at this path or adjust accordingly):

```bash
python manage.py import_truckstops fuel_api/data/fuel-prices-for-be-assessment.csv
```

The geocoding logic includes retry attempts with exponential backoff to mitigate temporary network or service issues. Some addresses may still fail to geocode.

If you want to skip geocoding (e.g., lat/lon already present), use:

```bash
python manage.py import_truckstops fuel_api/data/fuel-prices-for-be-assessment.csv --skip-geocode
```

### Run the Development Server
Start the local Django development server:

```bash
python manage.py runserver
```

The API server will be available at `http://127.0.0.1:8000/`.

### API Endpoint - Fuel Planning

- **URL:** `/api/fuel-plan/`
- **Method:** POST
- **Request Body:**
  ```json
  {
    "start": "Starting address in USA",
    "end": "Ending address in USA"
  }
  ```
- **Response:** JSON object containing route details, recommended fuel stops with cost, vehicle info, and total fuel cost.

When no reachable gas station is identified within the configured vehicle range, the API returns an informative error message suggesting to verify the route segments or add more truckstop data.

## Project Structure

```
fuel_optimizer/           # Django project settings, URLs, wsgi
fuel_api/                 # Main Django app for fuel optimization
 ├── management/commands/ # Custom management commands (data import)
 ├── services/            # Business logic for routing, geocoding, fuel planning
 ├── static/              # Frontend static files (JS, CSS)
 ├── templates/           # Frontend HTML templates
 ├── models.py            # Database models (Truckstops, etc.)
 ├── views.py             # API views (FuelPlanView)
 ├── serializers.py       # DRF serializers
 ├── urls.py              # API URLs
 └── apps.py              # App configuration
manage.py                 # Django management utility
requirements.txt          # Project dependencies
```

## Dependencies
- Django 5.x
- Django REST Framework
- requests library (for HTTP requests)

---

Leverage the Fuel Optimizer API to efficiently plan fuel stops along your routes and optimize fuel costs with ease.
