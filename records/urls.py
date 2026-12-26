from django.urls import path

from . import views

app_name = "records"

urlpatterns = [
    path("medical-info/", views.medical_info, name="medical_info"),
    path("allergy/<int:pk>/delete/", views.delete_allergy, name="delete_allergy"),
    path("medication/<int:pk>/delete/", views.delete_medication, name="delete_medication"),
    path("history/", views.history, name="history"),
    path("history/<int:pk>/delete/", views.delete_history, name="delete_history"),
    path("privacy/", views.privacy, name="privacy"),
    path("privacy/grant/<int:doctor_id>/", views.grant_access, name="grant_access"),
    path("privacy/revoke/<int:doctor_id>/", views.revoke_access, name="revoke_access"),
    path("shared/", views.shared_patients, name="shared_patients"),
    path("patient/<int:patient_id>/", views.patient_history, name="patient_history"),
        path("vault/", views.vault, name="vault"),
    path("documents/upload/", views.upload_document, name="upload_document"),
    path("documents/<int:pk>/", views.document_detail, name="document_detail"),
    path("documents/<int:pk>/file/", views.document_file, name="document_file"),
]