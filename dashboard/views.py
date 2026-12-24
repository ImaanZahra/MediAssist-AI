from django.contrib.auth.decorators import login_required
from django.db import models
from django.shortcuts import render
from django.views.decorators.cache import never_cache


from cases.models import Case

ROLE_TEMPLATES = {
    "patient": "dashboard/patient.html",
    "doctor": "dashboard/doctor.html",
    "clinic_staff": "dashboard/clinic.html",
    "clinic_admin": "dashboard/clinic.html",
    "super_admin": "dashboard/admin.html",
}

REVIEWED = [Case.Status.APPROVED, Case.Status.MODIFIED, Case.Status.REJECTED]

@never_cache
@login_required
def home(request):
    role = request.user.role
    template = ROLE_TEMPLATES.get(role, "dashboard/patient.html")

    if role == "doctor":
        context = doctor_context(request.user)
    elif role == "patient":
        context = patient_context(request.user)
    else:
        context = {
            "cards": [
                {"title": "Recent cases", "value": 0},
                {"title": "Pending reports", "value": 0},
                {"title": "Notifications", "value": 0},
            ]
        }
    return render(request, template, context)


def patient_context(user):
    mine = Case.objects.filter(patient=user)
    return {
        "total_cases": mine.count(),
        "awaiting_count": mine.filter(status=Case.Status.AWAITING_REVIEW).count(),
        "reviewed_count": mine.filter(status__in=REVIEWED).count(),
        "recent_cases": mine.select_related("assigned_doctor")[:5],
    }


def doctor_context(user):
    pending = Case.objects.filter(
        assigned_doctor=user, status=Case.Status.AWAITING_REVIEW
    )
    pending_total = pending.count()

    priority = models.Case(
        models.When(triage_level="emergency", then=0),
        models.When(triage_level="urgent", then=1),
        models.When(triage_level="routine_consult", then=2),
        models.When(triage_level="routine_followup", then=3),
        default=4,
        output_field=models.IntegerField(),
    )

    levels = [
        ("Emergency", "emergency", "bg-red-500"),
        ("Urgent", "urgent", "bg-amber-500"),
        ("Routine consultation", "routine_consult", "bg-teal-500"),
        ("Routine follow-up", "routine_followup", "bg-gray-400"),
    ]
    breakdown = []
    for label, key, color in levels:
        n = pending.filter(triage_level=key).count()
        breakdown.append({
            "label": label,
            "count": n,
            "percent": round(n * 100 / pending_total) if pending_total else 0,
            "color": color,
        })

    mine = Case.objects.filter(assigned_doctor=user)
    return {
        "pending_count": pending_total,
        "urgent_count": pending.filter(triage_level__in=["emergency", "urgent"]).count(),
        "low_confidence_count": pending.filter(ai_confidence__lt=0.7).count(),
        "reviewed_count": mine.filter(status__in=REVIEWED).count(),
        "patients_count": mine.values("patient").distinct().count(),
        "breakdown": breakdown,
        "queue": pending.select_related("patient")
        .annotate(priority=priority)
        .order_by("priority", "created_at")[:10],
        "recent_reviews": mine.filter(status__in=REVIEWED)
        .select_related("patient")
        .order_by("-updated_at")[:5],
    }