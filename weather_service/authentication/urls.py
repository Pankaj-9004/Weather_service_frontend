from django.urls import path
from .import views

app_name = "authentication"

urlpatterns = [
    path("signin/", views.signin, name="signin"),
    path("signup/", views.signup, name="signup"),
    path("signout/", views.signout, name='signout'),
    path("reset-password/", views.reset_password, name="reset-password"),
    path("handle-supabase-redirect/", views.handle_supabase_redirect, name="handle-supabase-redirect"),
    path("update-password/", views.update_password, name="update-password"),
    path('auth/callback', views.auth_callback, name='auth_callback'),
    path('store-sso-tokens/', views.store_sso_tokens, name='store_sso_tokens'),
]