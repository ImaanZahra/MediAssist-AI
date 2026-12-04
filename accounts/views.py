from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from .forms import DoctorSignupForm, EmailLoginForm, PatientSignupForm, ProfileForm

from .forms import EmailLoginForm, PatientSignupForm, ProfileForm


class RoleLoginView(LoginView):
    authentication_form = EmailLoginForm
    template_name = "accounts/login.html"
    redirect_authenticated_user = True

@never_cache
@login_required
def profile(request):
    form = ProfileForm(request.POST or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profile updated.")
        return redirect("profile")
    return render(request, "accounts/profile.html", {"form": form})


def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard:home")
    form = PatientSignupForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome to MediAssist AI!")
        return redirect("dashboard:home")
    return render(request, "accounts/signup.html", {"form": form})

def doctor_signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard:home")
    form = DoctorSignupForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("signup_pending")
    return render(request, "accounts/doctor_signup.html", {"form": form})


def signup_pending(request):
    return render(request, "accounts/signup_pending.html")