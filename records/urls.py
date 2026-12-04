from django.urls import path

from . import views

app_name = "records"

urlpatterns = [
    path("medical-info/", views.medical_info, name="medical_info"),
    path("allergy/<int:pk>/delete/", views.delete_allergy, name="delete_allergy"),
    path("medication/<int:pk>/delete/", views.delete_medication, name="delete_medication"),
]