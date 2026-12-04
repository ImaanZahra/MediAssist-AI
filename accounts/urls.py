from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views

urlpatterns = [
    path("login/", views.RoleLoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("profile/", views.profile, name="profile"),
    path("signup/", views.signup, name="signup"),
    path("doctor/signup/", views.doctor_signup, name="doctor_signup"),
    path("signup/pending/", views.signup_pending, name="signup_pending"),
]