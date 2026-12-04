from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from .models import User, DoctorProfile
from django.db import transaction

class EmailLoginForm(AuthenticationForm):
    username = forms.EmailField(label="Email")

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_approved:
            raise forms.ValidationError(
                "Your account is awaiting approval.", code="unapproved"
            )

class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "phone"]

class PatientSignupForm(UserCreationForm):
    consent = forms.BooleanField(
        required=True,
        label="I consent to the collection and use of my data as described in the privacy notice.",
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("email", "first_name", "last_name", "phone")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = user.email
        user.role = User.Role.PATIENT
        user.is_approved = True
        if commit:
            user.save()
        return user

class DoctorSignupForm(UserCreationForm):
    specialization = forms.CharField(max_length=100)
    license_number = forms.CharField(max_length=50, label="PMDC licence number")
    qualification = forms.CharField(max_length=150, help_text="For example: MBBS, FCPS")
    hospital = forms.CharField(max_length=150, required=False, label="Hospital / clinic")
    years_of_experience = forms.IntegerField(min_value=0, max_value=60, initial=0)
    consent = forms.BooleanField(
        label="I confirm that this information is correct and agree to its verification by MediAssist AI administrators."
    )

    field_order = [
        "first_name", "last_name", "email", "phone",
        "specialization", "license_number", "qualification",
        "hospital", "years_of_experience",
        "password1", "password2", "consent",
    ]

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("email", "first_name", "last_name", "phone")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean_license_number(self):
        number = self.cleaned_data["license_number"].strip()
        if DoctorProfile.objects.filter(license_number__iexact=number).exists():
            raise forms.ValidationError("This licence number is already registered.")
        return number

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = user.email
        user.role = User.Role.DOCTOR
        user.is_approved = False
        user.save()
        DoctorProfile.objects.create(
            user=user,
            specialization=self.cleaned_data["specialization"],
            license_number=self.cleaned_data["license_number"],
            qualification=self.cleaned_data["qualification"],
            hospital=self.cleaned_data["hospital"],
            years_of_experience=self.cleaned_data["years_of_experience"],
        )
        return user