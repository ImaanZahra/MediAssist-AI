from django.contrib import admin

from .models import Case, XRayImage


@admin.register(Case)
class CaseAdmin(admin.ModelAdmin):
    list_display = ("id", "patient", "body_region", "status", "triage_level", "assigned_doctor", "created_at")
    list_filter = ("status", "triage_level", "body_region")

@admin.register(XRayImage)
class XRayImageAdmin(admin.ModelAdmin):
    list_display = ("id", "case", "original_name", "uploaded_at")