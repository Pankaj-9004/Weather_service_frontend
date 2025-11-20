# Weather Service Dashboard

A Django-based web application that provides weather analytics and reporting capabilities. This frontend service integrates with a FastAPI backend to deliver real-time weather data, forecasts, and comprehensive reports for multiple cities.

## Features

### Authentication
- **User Registration & Login**: Secure signup/signin with email verification support
- **Password Management**: Reset and update password functionality
- **OAuth Integration**: Google SSO authentication via Supabase
- **Session Management**: Token-based authentication with FastAPI backend

### Weather Dashboard
- **Real-time Weather Data**: View current weather conditions for selected cities
- **7-Day Forecast**: Daily temperature predictions with weather icons
- **Weather Summary**: Average, maximum, and minimum temperature statistics
- **Humidity Tracking**: Monitor humidity levels across time periods
- **Multi-City Support**: Switch between different cities seamlessly

### City Management
- **Add Cities**: Register new cities with coordinates (latitude/longitude)
- **Search Functionality**: Filter cities by name or country
- **City Database**: Manage multiple locations for weather tracking

### Reports & Analytics
- **Weekly Reports**: Comprehensive weather analysis for 7-day periods
- **Visual Charts**: Temperature trends and daily averages
- **PDF Export**: Download professional weather reports with charts
- **Data Insights**: Statistical summaries with data point counts

### User Profile
- **Profile Management**: View and manage user information
- **Session Persistence**: Maintain user state across sessions

## Technology Stack

- **Framework**: Django 5.2.6
- **Python**: 3.x
- **Frontend**: HTML templates with Django templating engine
- **HTTP Client**: Requests library for FastAPI integration
- **PDF Generation**: ReportLab for report exports
- **Database**: SQLite (development)
- **Authentication**: Token-based with Supabase integration

## Project Structure

```
weather_service/
├── authentication/          # User authentication module
│   ├── templates/          # Auth-related HTML templates
│   ├── static/             # CSS and static assets
│   ├── views.py            # Authentication views
│   └── urls.py             # Auth URL routing
├── weather/                # Main weather application
│   ├── templates/          # Weather dashboard templates
│   ├── static/             # Weather app static files
│   ├── views.py            # Weather views and logic
│   ├── urls.py             # Weather URL routing
│   └── decorators.py       # Custom authentication decorator
├── weather_service/        # Django project settings
│   ├── settings.py         # Configuration
│   └── urls.py             # Root URL configuration
├── templates/              # Shared templates
├── manage.py               # Django management script
└── requirements.txt        # Python dependencies
```

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager
- FastAPI backend service running (default: http://127.0.0.1:8000/api/v1)

### Setup Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd weather_service
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   ```

3. **Activate virtual environment**
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - Linux/Mac:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Configure settings**
   
   Update `weather_service/weather_service/settings.py` with your configuration:
   ```python
   # FastAPI Backend URL
   FASTAPI_BASE_URL = "http://127.0.0.1:8000/api/v1"
   
   # Supabase Configuration (for OAuth)
   SUPABASE_URL = "your-supabase-url"
   SUPABASE_ANON_KEY = "your-supabase-anon-key"
   
   # Security
   SECRET_KEY = "your-secret-key"
   DEBUG = False  # Set to False in production
   ```

6. **Run migrations**
   ```bash
   cd weather_service
   python manage.py migrate
   ```

7. **Start development server**
   ```bash
   python manage.py runserver
   ```

8. **Access the application**
   
   Open your browser and navigate to: `http://127.0.0.1:8000`

## Configuration

### Environment Variables

For production deployment, consider using environment variables for sensitive data:

- `SECRET_KEY`: Django secret key
- `DEBUG`: Debug mode (True/False)
- `FASTAPI_BASE_URL`: Backend API endpoint
- `SUPABASE_URL`: Supabase project URL
- `SUPABASE_ANON_KEY`: Supabase anonymous key

### Database

The application uses SQLite by default. For production, configure PostgreSQL or MySQL in `settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'your_db_name',
        'USER': 'your_db_user',
        'PASSWORD': 'your_db_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## Usage

### User Registration
1. Navigate to `/signup/`
2. Fill in registration form (first name, last name, email, password)
3. Verify email if required
4. Login with credentials

### Adding Cities
1. Login to dashboard
2. Navigate to "Cities" section
3. Click "Add City"
4. Enter city name, country, latitude, and longitude
5. Submit to add city to database

### Viewing Weather Data
1. Select a city from the dashboard dropdown
2. View current weather conditions
3. Check 7-day forecast
4. Review weather summary statistics

### Generating Reports
1. Navigate to "Reports" section
2. Select a city
3. Choose time period (default: 7 days)
4. Click "Generate Report"
5. Download PDF report if needed

## API Integration

This Django application communicates with a FastAPI backend. Required endpoints:

### Authentication Endpoints
- `POST /authentication/signup/` - User registration
- `POST /authentication/signin/` - User login
- `POST /authentication/signout/` - User logout
- `POST /authentication/reset-password/` - Password reset
- `POST /authentication/update-password/` - Update password
- `POST /authentication/auth/google/exchange-code` - OAuth callback

### Weather Endpoints
- `GET /weather/latest?city_id={id}` - Latest weather data
- `GET /weather/summary?city_id={id}&from={date}&to={date}` - Weather summary
- `GET /weather/?city_id={id}&from={date}&to={date}` - Weather data range

### City Endpoints
- `GET /cities/get-all-cities` - List all cities
- `POST /cities/add-city` - Add new city

### Report Endpoints
- `GET /reports/weekly?city_id={id}` - Weekly weather report with charts

## Dependencies

```
Django==5.2.6          # Web framework
requests==2.32.5       # HTTP client
reportlab==4.4.4       # PDF generation
pillow==11.3.0         # Image processing
```

See `requirements.txt` for complete list.

## Security Notes

⚠️ **Important for Production:**

1. Change `SECRET_KEY` in settings.py
2. Set `DEBUG = False`
3. Configure `ALLOWED_HOSTS`
4. Use environment variables for sensitive data
5. Enable HTTPS
6. Use secure session cookies
7. Implement rate limiting
8. Regular security updates

## Development

### Running Tests
```bash
python manage.py test
```

### Creating Superuser
```bash
python manage.py createsuperuser
```

### Collecting Static Files
```bash
python manage.py collectstatic
```

## Troubleshooting

### Cannot connect to FastAPI backend
- Ensure FastAPI service is running on configured URL
- Check `FASTAPI_BASE_URL` in settings.py
- Verify network connectivity

### Session/Login Issues
- Clear browser cookies
- Check session middleware is enabled
- Verify token storage in session

### PDF Generation Errors
- Ensure ReportLab is installed correctly
- Check chart data is base64 encoded
- Verify sufficient memory for PDF generation

## 📝 License

This project is open source and available under the MIT License.

## 👤 Author

Pankaj Sharma
- Email: dmpankajsharma@gmail.com
