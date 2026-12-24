from django.urls import path
from . import views

app_name = "cases"

urlpatterns = [
    path("submit/", views.submit_case, name="submit"),
    path("<int:pk>/", views.case_detail, name="detail"),
    path("image/<int:pk>/", views.xray_file, name="image"),
]