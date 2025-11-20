from django.shortcuts import render, redirect, HttpResponse
from django.conf import settings
import requests
from datetime import datetime, timezone, timedelta
from django.contrib import messages
from .decorators import fastapi_login_required
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from io import BytesIO
import base64
from django.core import signing 

# Create your views here.

# Dashboard
@fastapi_login_required
def dashboard(request):
    fastapi_url = f"{settings.FASTAPI_BASE_URL}"
    timeout = 10
    # Forward range: today → today + 7 (UTC)
    today_utc = datetime.now(timezone.utc).date()
    from_date = today_utc
    to_date = from_date + timedelta(days=7)

    latest = []
    summary = {
        "avg_temp": None, "max_temp": None, "min_temp": None,
        "avg_humidity": None, "data_points": 0
    }
    error = None

    # Generate next 7 days starting from tomorrow
    next_days = [(today_utc + timedelta(days=i)).strftime("%a") for i in range(1, 8)]

    # Get cities data first to determine city_id
    cities_data = get_cities_data(fastapi_url)

    # Determine city_id: from URL parameter or first city in database
    city_id = request.GET.get('city_id')
    if not city_id and cities_data:
        city_id = str(cities_data[0]['id'])
    elif not city_id:
        # No cities available
        city_id = None
        error = "No cities available. Please add cities first."

    # Validate city_id exists in database
    selected_city = None
    if city_id:
        for city in cities_data:
            if str(city['id']) == city_id:
                selected_city = city
                break

        if not selected_city:
            # City not found - render 404 template
            return render(request, "weather/404.html")

    # Set city label based on selected city
    city_label = "Select a City"
    if selected_city:
        city_label = f"{selected_city['name']}, {selected_city['country']}"

    # Only fetch weather data if we have a valid city_id
    if selected_city:
        try:
            r_latest = requests.get(f"{fastapi_url}/weather/latest", params={"city_id": city_id}, timeout=timeout)
            r_latest.raise_for_status()
            latest = r_latest.json() or []

            r_summary = requests.get(
                f"{fastapi_url}/weather/summary",
                params={"city_id": city_id, "from": from_date.isoformat(), "to": to_date.isoformat()},
                timeout=timeout
            )
            r_summary.raise_for_status()
            summary = r_summary.json() or summary

        except requests.RequestException as e:
            error = f"Failed to load data from FastAPI: {e}"

    # Get 7-day forecast data
    forecast_data = []
    if selected_city:
        try:
            # Calculate next 7 days (starting from tomorrow)
            forecast_dates = []
            for i in range(1, 8):  # Days 1-7 (tomorrow to 7 days ahead)
                forecast_date = today_utc + timedelta(days=i)
                forecast_dates.append(forecast_date)

            # Fetch weather data for next 7 days
            for forecast_date in forecast_dates:
                day_start = datetime.combine(forecast_date, datetime.min.time())
                day_end = datetime.combine(forecast_date, datetime.max.time())

                r_forecast = requests.get(
                    f"{fastapi_url}/weather/",
                    params={
                        "city_id": city_id,
                        "from": day_start.date().isoformat(),
                        "to": day_end.date().isoformat()
                    },
                    timeout=timeout
                )
                r_forecast.raise_for_status()
                day_data = r_forecast.json() or []

                if day_data:
                    # Extract temperatures for the day
                    temperatures = [reading['temp'] for reading in day_data if reading.get('temp') is not None]

                    if temperatures:
                        # Calculate average temperature for the day
                        avg_temp = sum(temperatures) / len(temperatures)

                        # Get most common condition for icon selection
                        conditions = [reading.get('description', '') for reading in day_data]
                        most_common_condition = max(set(conditions), key=conditions.count) if conditions else ''

                        # Simple icon mapping based on condition
                        icon = "☀️"  # Default sunny
                        if 'cloud' in most_common_condition.lower():
                            icon = "☁️"
                        elif 'rain' in most_common_condition.lower():
                            icon = "🌧️"
                        elif 'clear' in most_common_condition.lower() or 'sunny' in most_common_condition.lower():
                            icon = "☀️"
                        elif 'partly' in most_common_condition.lower() or 'partially' in most_common_condition.lower():
                            icon = "⛅"

                        forecast_data.append({
                            'date': forecast_date,
                            'day': forecast_date.strftime("%a"),
                            'temp': round(avg_temp, 1),  # Single daily temperature (average)
                            'icon': icon,
                            'condition': most_common_condition
                        })
                    else:
                        # No data for this day
                        forecast_data.append({
                            'date': forecast_date,
                            'day': forecast_date.strftime("%a"),
                            'temp': '--',
                            'icon': '❓',
                            'condition': 'No data'
                        })

        except requests.RequestException as e:
            # If forecast fails, create empty forecast data
            for i in range(1, 8):
                forecast_date = today_utc + timedelta(days=i)
                forecast_data.append({
                    'date': forecast_date,
                    'day': forecast_date.strftime("%a"),
                    'temp': '--',  # Single daily temperature
                    'icon': '❓',
                    'condition': 'No data'
                })
    
    else:
        # No selected city - create empty forecast data
        for i in range(1, 8):
            forecast_date = today_utc + timedelta(days=i)
            forecast_data.append({
                'date': forecast_date,
                'day': forecast_date.strftime("%a"),
                'temp': '--',
                'icon': '❓',
                'condition': 'No data'
            })

    # Get user info from session
    user_name = f"{request.session.get('user_first_name', '')} {request.session.get('user_last_name', '')}".strip() or "User"
    user_email = request.session.get('user_email', '')

    context = {
        "page_title": "Dashboard",
        "city_id": city_id,
        "city_label": city_label,
        "from_date": from_date.isoformat(),
        "to_date": to_date.isoformat(),
        "latest": latest,
        "summary": summary,   # dict with avg/max/min, avg_humidity, data_points
        "error": error,
        "next_days": next_days,
        "forecast_data": forecast_data,  # 7-day forecast data
        "user_name": user_name,
        "user_email": user_email,
        "cities": cities_data,
    }

    return render(request, "weather/dashboard.html", context)


# ------------- Cities Functionality -------------

# Add City
def add_city(request):
    fastapi_url = f"{settings.FASTAPI_BASE_URL}"
    timeout = 10

    if request.method == "POST":
        city_name = request.POST.get("city_name", "").strip()
        country = request.POST.get("country", "").strip()
        lat = request.POST.get("lat", "").strip()
        lon = request.POST.get("lon", "").strip()

        # Validate all fields are provided
        if not all([city_name, country, lat, lon]):
            messages.error(request, "All fields are required (City name, Country, Latitude, Longitude)")
            return redirect('weather:cities')
        
        # Validate and convert coordinates
        try:
            lat_float = float(lat)
            lon_float = float(lon)
        except ValueError:
            messages.error(request, "Latitude and Longitude must be valid numbers")
            return redirect('weather:cities')
        
        # Payload for FastAPI
        payload = {
            "name": city_name,
            "country": country,
            "lat": lat_float,
            "lon": lon_float,
        }

        try:
            # Send to FastAPI /add-city endpoint
            response = requests.post(f"{fastapi_url}/cities/add-city", json=payload, timeout=timeout)
            
            if response.status_code == 200:
                messages.success(request, "City added successfully!")
                return redirect('weather:cities')
            elif response.status_code == 400:
                error_data = response.json()
                messages.error(request, error_data.get("detail", "City already exists or failed to insert"))
                return redirect('weather:cities')
            else:
                messages.error(request, "Server error occurred while adding city")
                return redirect('weather:cities')
                
        except requests.RequestException:
            messages.error(request, "Unable to connect to server. Please try again.")
            return redirect('weather:cities')
    
    # For non-POST requests, redirect to cities
    messages.error(request, "Invalid request method")
    return redirect('weather:cities')


# Get all cities data
def get_cities_data(fastapi_url, search_term=None, timeout=10):
    try:
        # Get all cities from FastAPI
        response = requests.get(f"{fastapi_url}/cities/get-all-cities", timeout=timeout)
        response.raise_for_status()
        all_cities = response.json() or []

        # Filter in Django (if search term provided)
        if search_term:
            search_lower = search_term.lower()
            cities_data = [
                city for city in all_cities 
                if search_lower in city['name'].lower() or search_lower in city['country'].lower()
            ]
        else:
            cities_data = all_cities
        
        return cities_data
        
    except requests.RequestException as e:
        return []


# Cities Page in dashboard
@fastapi_login_required
def cities(request):
    # Handle POST requests (city creation)
    if request.method == "POST":
        return add_city(request)
    
    # Extract user info and search term
    user_name = f"{request.session.get('user_first_name', '')} {request.session.get('user_last_name', '')}".strip() or "User"
    user_email = request.session.get('user_email', '')
    search_term = request.GET.get('search', '').strip()
    
    # Get cities data using separate function
    fastapi_url = f"{settings.FASTAPI_BASE_URL}"
    cities_data = get_cities_data(fastapi_url, search_term)
    
    context = {
        "page_title": "Cities",
        "cities": cities_data,
        "user_name": user_name,
        "user_email": user_email,
        "search_term": search_term,
    }
    
    return render(request, "weather/cities.html", context)


# ------------- Reports Functionality -------------

# Reports
@fastapi_login_required
def reports(request):
    # Get user info from session
    user_name = f"{request.session.get('user_first_name', '')} {request.session.get('user_last_name', '')}".strip() or "User"
    user_email = request.session.get('user_email', '')

    fastapi_url = f"{settings.FASTAPI_BASE_URL}"
    timeout = 10

    # Default values
    cities = []
    report_data = None
    error = None
    selected_city_id = None
    period = '7'
    report_generated_at = None
    daily_chart_b64 = None
    trend_chart_b64 = None

    # Get cities list from FastAPI
    try:
        cities_response = requests.get(f"{fastapi_url}/cities/get-all-cities", timeout=timeout)
        cities_response.raise_for_status()
        cities = cities_response.json() or []

    except requests.RequestException as e:
        error = f"Failed to load cities: {e}"
        cities = []

    # Handle POST request for report generation
    if request.method == "POST":
        selected_city_id = request.POST.get('city_id')
        period = request.POST.get('period', '7')

        # Generate report if we have valid parameters
        if selected_city_id and not error:
            try:
                city_id = int(selected_city_id)

                # Call FastAPI weekly report endpoint
                report_response = requests.get(f"{fastapi_url}/reports/weekly", params={"city_id": city_id}, timeout=timeout)
                report_response.raise_for_status()
                data = report_response.json()
                
                # Extract report data and charts
                report_data = data
                daily_chart_b64 = data.get('daily_avg_chart')
                trend_chart_b64 = data.get('temp_trend_chart')
                report_generated_at = datetime.now().strftime("%B %d, %Y at %I:%M %p")

            except requests.RequestException as e:
                error = f"Failed to generate report: {e}"

            except (ValueError, TypeError) as e:
                error = "Invalid city selection"

    # Set default city if none selected (first city in list)
    if not selected_city_id and cities:
        selected_city_id = str(cities[0]['id'])

    # Prepare context for template
    context = {
        "page_title": "Reports",
        "user_name": user_name,
        "user_email": user_email,
        "cities": cities,
        "report_data": report_data,
        "error": error,
        "selected_city_id": selected_city_id,
        "period": period,
        "report_generated_at": report_generated_at,
        "daily_chart_b64": daily_chart_b64,
        "trend_chart_b64": trend_chart_b64,
    }

    return render(request, "weather/reports.html", context)


# Download PDF's
def download_pdf_reports(request):
    city_id = request.GET.get('city_id')
    
    if not city_id:
        return HttpResponse("City ID is required", status=400)
    
    try:
        # Get data and charts from FastAPI
        report_response = requests.get(f"{settings.FASTAPI_BASE_URL}/reports/weekly", params={"city_id": city_id}, timeout=30)
        
        if report_response.status_code == 200:
            data = report_response.json()
            
            # Create PDF
            buffer = BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4)
            styles = getSampleStyleSheet()
            
            # Custom styles for better design
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                spaceAfter=12,
                textColor=colors.HexColor('#1e293b'),
                alignment=1
            )
            
            subtitle_style = ParagraphStyle(
                'Subtitle',
                parent=styles['Normal'],
                fontSize=12,
                textColor=colors.HexColor('#64748b'),
                alignment=1
            )
            
            section_title_style = ParagraphStyle(
                'SectionTitle',
                parent=styles['Heading2'],
                fontSize=16,
                spaceAfter=8,
                textColor=colors.HexColor('#1e40af'),
                borderColor=colors.HexColor('#e2e8f0'),
                borderWidth=1,
                borderPadding=8
            )
            
            story = []
            
            # HEADER SECTION
            story.append(Spacer(1, 20))
            
            # Main title
            story.append(Paragraph("Weather Analytics Report", title_style))
            story.append(Spacer(1, 8))
            story.append(Paragraph(f"Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", subtitle_style))
            story.append(Spacer(1, 15))
            
            # SUMMARY TABLE - Enhanced Design
            summary_data = [
                ["Weather Summary", ""],
                ["Average Temperature", f"{data.get('avg_temp', 'N/A')}°C"],
                ["Maximum Temperature", f"{data.get('max_temp', 'N/A')}°C"],
                ["Minimum Temperature", f"{data.get('min_temp', 'N/A')}°C"],
                ["Average Humidity", f"{data.get('avg_humidity', 'N/A')}%"],
                ["Data Points", str(data.get('data_points', 'N/A'))]
            ]
            
            # Create table with better styling
            table = Table(summary_data, colWidths=[4*inch, 2.5*inch])
            table.setStyle(TableStyle([
                # Header styling
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#059669')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 14),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                
                # Data rows styling
                ('BACKGROUND', (0, 1), (0, -1), colors.HexColor('#f8fafc')),
                ('BACKGROUND', (1, 1), (1, -1), colors.HexColor('#f1f5f9')),
                ('ALIGN', (0, 1), (0, -1), 'LEFT'),
                ('ALIGN', (1, 1), (1, -1), 'CENTER'),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 11),
                ('TEXTCOLOR', (0, 1), (0, -1), colors.HexColor('#374151')),
                ('TEXTCOLOR', (1, 1), (1, -1), colors.HexColor('#1f2937')),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e2e8f0')),
                ('BOX', (0, 0), (-1, -1), 2, colors.HexColor('#cbd5e1')),
                ('TOPPADDING', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ]))
            
            story.append(table)
            story.append(Spacer(1, 20))
            
            # CHARTS SECTION
            daily_chart_b64 = data.get('daily_avg_chart', '')
            trend_chart_b64 = data.get('temp_trend_chart', '')
            
            if daily_chart_b64 or trend_chart_b64:
                # Charts section header
                story.append(Paragraph("Visual Analytics", section_title_style))
                story.append(Spacer(1, 15))
            
            # Daily Average Chart
            if daily_chart_b64:
                try:
                    chart_image = BytesIO(base64.b64decode(daily_chart_b64))
                    story.append(Paragraph("Daily Average Temperature Trend", styles['Heading3']))
                    story.append(Spacer(1, 8))
                    story.append(Image(chart_image, width=7*inch, height=3.5*inch))
                    story.append(Spacer(1, 15))
                except Exception as e:
                    story.append(Paragraph("Daily Average Chart: Error loading visualization", styles['Normal']))
            
            # Temperature Trend Chart
            if trend_chart_b64:
                try:
                    chart_image = BytesIO(base64.b64decode(trend_chart_b64))
                    story.append(Paragraph("Temperature Progression Over Time", styles['Heading3']))
                    story.append(Spacer(1, 8))
                    story.append(Image(chart_image, width=7*inch, height=3.5*inch))
                    story.append(Spacer(1, 15))
                except Exception as e:
                    story.append(Paragraph("Temperature Trend Chart: Error loading visualization", styles['Normal']))
            
            # FOOTER SECTION  
            footer_style = ParagraphStyle(
                'Footer',
                parent=styles['Normal'],
                fontSize=9,
                textColor=colors.HexColor('#059669'),
                alignment=1
            )
            story.append(Paragraph("Generated by Weather Service Analytics Dashboard", footer_style))
            story.append(Paragraph("© 2024 Weather Analytics Platform", footer_style))
            
            # Build PDF
            doc.build(story)
            buffer.seek(0)
            
            return HttpResponse(
                buffer.read(),
                content_type='application/pdf',
                headers={'Content-Disposition': f'attachment; filename="weather_analytics_report_{city_id}.pdf"'}
            )
        
        return HttpResponse(f"Failed to generate report: {report_response.status_code}", status=500)
        
    except requests.RequestException as e:
        return HttpResponse(f"Error generating PDF report: {e}", status=500)


# ------------- Profile Functionality -------------
# Profile
@fastapi_login_required
def profile(request):
    # Get user info from session
    user_name = f"{request.session.get('user_first_name', '')} {request.session.get('user_last_name', '')}".strip() or "User"
    user_email = request.session.get('user_email', '')

    context = {
        "page_title": "Profile",
        "user_name": user_name,
        "user_email": user_email,
    }

    return render(request, "weather/profile.html", context)
