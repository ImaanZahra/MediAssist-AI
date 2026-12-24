from django.conf import settings
from django.db import models
import os
import uuid


class Case(models.Model):
    class BodyRegion(models.TextChoices):
        CHEST = "chest", "Chest"
        UPPER_LIMB = "upper_limb", "Upper limb"
        LOWER_LIMB = "lower_limb", "Lower limb"
        SPINE = "spine", "Spine"
        OTHER = "other", "Other"

    class Status(models.TextChoices):
        UPLOADED = "uploaded", "Uploaded"
        QUALITY_CHECK = "quality_check", "Quality check"
        AI_ANALYSED = "ai_analysed", "AI analysed"
        AWAITING_REVIEW = "awaiting_review", "Awaiting doctor review"
        APPROVED = "approved", "Approved"
        MODIFIED = "modified", "Modified by doctor"
        REJECTED = "rejected", "Rejected"

    class Triage(models.TextChoices):
        EMERGENCY = "emergency", "Emergency"
        URGENT = "urgent", "Urgent"
        ROUTINE_CONSULT = "routine_consult", "Routine consultation"
        ROUTINE_FOLLOWUP = "routine_followup", "Routine follow-up"

    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="cases",
    )
    assigned_doctor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_cases",
    )
    body_region = models.CharField(max_length=20, choices=BodyRegion.choices)
    symptoms = models.TextField(blank=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.UPLOADED
    )
    triage_level = models.CharField(
        max_length=20, choices=Triage.choices, blank=True
    )
    ai_finding = models.CharField(max_length=200, blank=True)
    ai_confidence = models.FloatField(null=True, blank=True)
    doctor_comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Case #{self.pk} - {self.patient} - {self.get_body_region_display()}"

def xray_upload_path(instance, filename):
    ext = os.path.splitext(filename)[1].lower()
    return f"xrays/{instance.case.patient_id}/{uuid.uuid4().hex}{ext}"


class XRayImage(models.Model):
    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to=xray_upload_path)
    original_name = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"X-ray {self.pk} for case #{self.case_id}"