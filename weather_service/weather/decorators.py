from functools import wraps
from django.shortcuts import redirect


# Custom login required decorator for fastapi
def fastapi_login_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        token = request.session.get("access_token")
        if token:
            # User is "authenticated" via FastAPI token
            return view_func(request, *args, **kwargs)
        else:
            # Not authenticated → redirect to signin with next parameter
            return redirect(f"/signin/?next={request.path}")
    return _wrapped_view
