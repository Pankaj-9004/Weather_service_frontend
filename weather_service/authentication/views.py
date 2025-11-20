from django.shortcuts import render, redirect
from django.conf import settings
from django.contrib import messages
import requests
from django.views.decorators.cache import never_cache

# Create your views here.

# Sign up
def signup(request):
    context = {
        "first_name": "",
        "last_name": "",
        "email": ""
    }

    if request.method == "POST":
        # Get form data
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        confirm_password = request.POST.get("confirm_password", "")

        # Update context for form refill
        context.update({
            "first_name": first_name,
            "last_name": last_name,
            "email": email
        })

        # Payload for FastAPI endpoint
        payload = {
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
            "password": password,
            "confirm_password": confirm_password
        }

        # FastAPI registration endpoint URL
        fastapi_url = f"{settings.FASTAPI_BASE_URL}/authentication/signup/"

        try:
            response = requests.post(fastapi_url, json=payload)
            data = response.json()  # get JSON response

            if response.status_code == 200:
                # Immediate access granted
                request.session["access_token"] = data.get("access_token")
                messages.success(request, "Registered successfully!")
                return redirect('authentication:signin')
            
            elif response.status_code == 202:
                # Email verification required
                user_id = data.get("user_id")  # Store for verification tracking
                if user_id:
                    request.session["user_id"] = user_id
                messages.success(request, data.get("message", "Please verify your email to complete registration."))
                return redirect('authentication:signin')
            
            elif response.status_code >= 400:
                # Handle Pydantic or API errors
                errors = data.get("detail", "Registration failed.")
                if isinstance(errors, list):
                    for err in errors:
                        messages.error(request, err.get("msg", str(err)))
                else:
                    messages.error(request, str(errors) or "Registration failed. Please try again.")
            
        except requests.exceptions.RequestException as e:
            messages.error(request, f"Error connecting to the registration service: {e}")

    return render(request, "authentication/signup.html", context)


# Sign in
@never_cache
def signin(request):
    # Redirect immediately if user is already logged in
    if request.session.get("access_token"):
        # User is logged in, redirect to dashboard or next
        next_url = request.GET.get("next") or "/"
        return redirect(next_url)
    
    next_url = request.GET.get("next")
    context = {"email": ""}

    # Get data from the POST request
    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")

        # Update context for form refill
        context["email"] = email

        # Payload for FastAPI endpoint
        payload = {
            "email": email,
            "password": password
        }

        # FastAPI registration endpoint URL
        fastapi_url = f"{settings.FASTAPI_BASE_URL}/authentication/signin/"

        try:
            response = requests.post(fastapi_url, json=payload)
            data = response.json()  # get JSON response

            if response.status_code == 200:
                # Immediate access granted
                request.session["access_token"] = data.get("access_token")
                # Store user information
                user_info = data.get("user", {})
                request.session["user_first_name"] = user_info.get("first_name", "")
                request.session["user_last_name"] = user_info.get("last_name", "")
                request.session["user_email"] = user_info.get("email", "")

                messages.success(request, f"Welcome back, {user_info.get('first_name', 'User')}!")
                # Redirect to next if provided, else dashboard
                redirect_url = request.POST.get("next") or next_url or "/"
                return redirect(redirect_url)
            
            elif response.status_code == 202:
                messages.warning(request, data.get("message", "Please verify your email to complete login."))
            
            else:
                # Handle Pydantic or API errors
                errors = data.get("detail", "Signin failed. Please try again.")
                if isinstance(errors, list):
                    for err in errors:
                        messages.error(request, err.get("msg", str(err)))
                else:
                    messages.error(request, str(errors) or "Signin failed. Please try again.")
            
        except requests.exceptions.RequestException as e:
            messages.error(request, f"Unable to connect to authentication service. Please try again.")
            
    return render(request, "authentication/signin.html", context)


# Sign out
def signout(request):
    token = request.session.get("access_token")
    if token:
        fastapi_url = f"{settings.FASTAPI_BASE_URL}/authentication/signout/"
        headers = {"Authorization": f"Bearer {token}"}

        try:
            requests.post(fastapi_url, headers=headers)
        except requests.exceptions.RequestException:
            messages.warning(request, "Error contacting logout service")

    request.session.flush()
    messages.success(request, "Signed out successfully")
    return redirect('authentication:signin')


# Reset Password
def reset_password(request):
    context = {"email": ""}

    # Get data from the POST request
    if request.method == "POST":
        email = request.POST.get("email", "").strip()

        # Update context for form refill
        context["email"] = email

        # Payload for FastAPI endpoint
        payload = {
            "email": email
        }

        # FastAPI registration endpoint URL
        fastapi_url = f"{settings.FASTAPI_BASE_URL}/authentication/reset-password/"

        try:
            response = requests.post(fastapi_url, json=payload)

            if response.status_code == 200:
                # Handle success response
                data = response.json()
                messages.success(request, data.get("message", "Reset email sent!"))
            
            elif response.status_code == 202:
                messages.warning(request, data.get("message", "Please verify your email to complete login."))

            else:
                # Handle Pydantic or API errors
                errors = data.get("detail", "Reset password failed. Please try again.")
                if isinstance(errors, list):
                    for err in errors:
                        messages.error(request, err.get("msg", str(err)))
                else:
                    messages.error(request, str(errors) or "Signin failed. Please try again.")
            
        except requests.exceptions.RequestException as e:
            messages.error(request, f"Unable to connect to reset password service. Please try again.")

    return render(request, "authentication/reset-password.html")


def handle_supabase_redirect(request):
    return render(request, "authentication/handle_redirect.html")


# Update Password
def update_password(request):
    # Extract access token from URL parameters
    access_token = request.GET.get('access_token', '').strip()

    if access_token:
        # Store token in session and redirect to clean URL
        request.session['reset_token'] = access_token
        return redirect('authentication:update-password')
    
    # Get token from session (for form submission)
    access_token = request.session.get('reset_token', '').strip()

    if not access_token:
        messages.error(request, "Invalid or expired reset link")
        return redirect('authentication:reset-password')

    if request.method == "POST":
        new_password = request.POST.get("new_password", "").strip()

        if new_password:
            payload = {
                "new_password": new_password,
                "access_token": access_token
            }

            try:
                response = requests.post(
                    f"{settings.FASTAPI_BASE_URL}/authentication/update-password/",
                    json=payload
                )
                
                if response.status_code == 200:
                    request.session.pop('reset_token', None)
                    messages.success(request, "Password updated successfully!")
                    return redirect('authentication:signin')
                
                else:
                    error_data = response.json()
                    messages.error(request, error_data.get("detail", "Update failed"))
            
            except requests.exceptions.RequestException:
                messages.error(request, "Unable to connect to server")

            except ValueError:
                messages.error(request, "Invalid response from server")

        else:
            messages.error(request, "Please enter your new password")

    context = {"access_token": access_token}
    return render(request, "authentication/update-password.html", context)


# Auth callback for SSO
def auth_callback(request):
    """Handle OAuth callback from Supabase"""
    code = request.GET.get('code')
    
    if not code:
        messages.error(request, "Authentication failed: No code received")
        return redirect('authentication:signin')
    
    try:
        # Call FastAPI backend to handle the code exchange
        fastapi_url = f"{settings.FASTAPI_BASE_URL}/authentication/auth/google/exchange-code"
        
        response = requests.post(
            fastapi_url,
            json={"code": code},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            access_token = data.get('access_token')
            refresh_token = data.get('refresh_token')
            user_info = data.get('user', {})
            
            # Store tokens and user info in Django session
            request.session['access_token'] = access_token
            request.session['refresh_token'] = refresh_token
            request.session['user_first_name'] = user_info.get('first_name', '')
            request.session['user_last_name'] = user_info.get('last_name', '')
            request.session['user_email'] = user_info.get('email', '')
            
            messages.success(request, f"Welcome, {request.session['user_first_name']}!")
            return redirect('/')
        else:
            error_detail = response.json().get('detail', 'Authentication failed')
            messages.error(request, f"Authentication failed: {error_detail}")
            return redirect('authentication:signin')
            
    except requests.RequestException as e:
        messages.error(request, f"Authentication error: {str(e)}")
        return redirect('authentication:signin')
    except Exception as e:
        messages.error(request, f"Unexpected error: {str(e)}")
        return redirect('authentication:signin')

# Storing tokens from fastapi
def store_sso_tokens(request):
    access_token = request.GET.get('access_token')
    refresh_token = request.GET.get('refresh_token')

    if access_token and refresh_token:
        # Store tokens in Django session
        request.session['access_token'] = access_token
        request.session['refresh_token'] = refresh_token
        request.session.modified = True

    # Redirect to dashboard
    return redirect('/')
