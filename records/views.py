from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from cases.models import Case
from django.http import FileResponse, Http404
from django.urls import reverse
from .forms import (AllergyForm, MedicationForm, SurgeryForm, FamilyHistoryForm,
                    DocumentUploadForm)
from .models import (Allergy, Medication, HistoryEntry, AccessGrant, MedicalDocument)

User = get_user_model()


@never_cache
@login_required
def medical_info(request):
    if request.user.role != "patient":
        messages.error(request, "Only patients can manage medical information.")
        return redirect("dashboard:home")

    allergy_form = AllergyForm(prefix="a")
    med_form = MedicationForm(prefix="m")

    if request.method == "POST":
        kind = request.POST.get("kind")
        if kind == "allergy":
            allergy_form = AllergyForm(request.POST, prefix="a")
            if allergy_form.is_valid():
                obj = allergy_form.save(commit=False)
                obj.patient = request.user
                obj.save()
                messages.success(request, "Allergy added.")
                return redirect("records:medical_info")
        elif kind == "medication":
            med_form = MedicationForm(request.POST, prefix="m")
            if med_form.is_valid():
                obj = med_form.save(commit=False)
                obj.patient = request.user
                obj.save()
                messages.success(request, "Medication added.")
                return redirect("records:medical_info")

    return render(request, "records/medical_info.html", {
        "allergies": Allergy.objects.filter(patient=request.user),
        "medications": Medication.objects.filter(patient=request.user),
        "allergy_form": allergy_form,
        "med_form": med_form,
    })


@login_required
@require_POST
def delete_allergy(request, pk):
    get_object_or_404(Allergy, pk=pk, patient=request.user).delete()
    messages.success(request, "Allergy removed.")
    return redirect("records:medical_info")


@login_required
@require_POST
def delete_medication(request, pk):
    get_object_or_404(Medication, pk=pk, patient=request.user).delete()
    messages.success(request, "Medication removed.")
    return redirect("records:medical_info")
def can_view_history(viewer, patient):
    if viewer == patient:
        return True
    if viewer.role != "doctor" or not viewer.is_approved:
        return False
    return (
        AccessGrant.objects.filter(patient=patient, doctor=viewer).exists()
        or Case.objects.filter(patient=patient, assigned_doctor=viewer).exists()
    )


@never_cache
@login_required
def history(request):
    if request.user.role != "patient":
        messages.error(request, "Only patients can manage their history.")
        return redirect("dashboard:home")

    surgery_form = SurgeryForm(prefix="s")
    family_form = FamilyHistoryForm(prefix="f")

    if request.method == "POST":
        kind = request.POST.get("kind")
        if kind == "surgery":
            surgery_form = SurgeryForm(request.POST, prefix="s")
            form, label = surgery_form, "Surgery"
            entry_kind = HistoryEntry.Kind.SURGERY
        elif kind == "family":
            family_form = FamilyHistoryForm(request.POST, prefix="f")
            form, label = family_form, "Family history entry"
            entry_kind = HistoryEntry.Kind.FAMILY
        else:
            return redirect("records:history")
        if form.is_valid():
            obj = form.save(commit=False)
            obj.patient = request.user
            obj.kind = entry_kind
            obj.save()
            messages.success(request, f"{label} added.")
            return redirect("records:history")

    entries = HistoryEntry.objects.filter(patient=request.user)
    return render(request, "records/history.html", {
        "surgeries": entries.filter(kind=HistoryEntry.Kind.SURGERY),
        "family": entries.filter(kind=HistoryEntry.Kind.FAMILY),
        "surgery_form": surgery_form,
        "family_form": family_form,
    })


@login_required
@require_POST
def delete_history(request, pk):
    get_object_or_404(HistoryEntry, pk=pk, patient=request.user).delete()
    messages.success(request, "Entry removed.")
    return redirect("records:history")


@never_cache
@login_required
def privacy(request):
    if request.user.role != "patient":
        messages.error(request, "Only patients can manage privacy settings.")
        return redirect("dashboard:home")
    doctors = User.objects.filter(role="doctor", is_approved=True).select_related("doctor_profile")
    granted_ids = set(
        AccessGrant.objects.filter(patient=request.user).values_list("doctor_id", flat=True)
    )
    return render(request, "records/privacy.html", {"doctors": doctors, "granted_ids": granted_ids})


@login_required
@require_POST
def grant_access(request, doctor_id):
    if request.user.role != "patient":
        raise Http404
    doctor = get_object_or_404(User, pk=doctor_id, role="doctor", is_approved=True)
    AccessGrant.objects.get_or_create(patient=request.user, doctor=doctor)
    messages.success(request, "Access granted.")
    return redirect("records:privacy")


@login_required
@require_POST
def revoke_access(request, doctor_id):
    AccessGrant.objects.filter(patient=request.user, doctor_id=doctor_id).delete()
    messages.success(request, "Access revoked.")
    return redirect("records:privacy")


@never_cache
@login_required
def shared_patients(request):
    if request.user.role != "doctor":
        messages.error(request, "Only doctors can view shared records.")
        return redirect("dashboard:home")
    grants = AccessGrant.objects.filter(doctor=request.user).select_related("patient")
    return render(request, "records/shared_patients.html", {"grants": grants})


@never_cache
@login_required
def patient_history(request, patient_id):
    patient = get_object_or_404(User, pk=patient_id, role="patient")
    if not can_view_history(request.user, patient):
        raise Http404
    entries = HistoryEntry.objects.filter(patient=patient)
    return render(request, "records/patient_history.html", {
        "patient": patient,
        "allergies": Allergy.objects.filter(patient=patient),
        "medications": Medication.objects.filter(patient=patient),
        "surgeries": entries.filter(kind=HistoryEntry.Kind.SURGERY),
        "family": entries.filter(kind=HistoryEntry.Kind.FAMILY),
    })
@never_cache
@login_required
def upload_document(request):
    if request.user.role != "patient":
        messages.error(request, "Only patients can upload documents.")
        return redirect("dashboard:home")
    form = DocumentUploadForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        doc = form.save(commit=False)
        doc.patient = request.user
        doc.original_name = form.cleaned_data["file"].name
        doc.save()
        messages.success(request, "Document uploaded to your medical record.")
        return redirect("records:vault")
    return render(request, "records/document_upload.html", {"form": form})


@never_cache
@login_required
def vault(request):
    if request.user.role != "patient":
        messages.error(request, "Only patients have a record list.")
        return redirect("dashboard:home")
    items = []
    for c in Case.objects.filter(patient=request.user):
        items.append({
            "kind": "X-ray case",
            "title": f"Case #{c.pk} - {c.get_body_region_display()}",
            "status": c.get_status_display(),
            "date": c.created_at,
            "url": reverse("cases:detail", args=[c.pk]),
        })
    for d in MedicalDocument.objects.filter(patient=request.user):
        items.append({
            "kind": d.get_doc_type_display(),
            "title": d.title,
            "status": "",
            "date": d.uploaded_at,
            "url": reverse("records:document_detail", args=[d.pk]),
        })
    items.sort(key=lambda i: i["date"], reverse=True)
    return render(request, "records/vault.html", {"items": items})


def _get_document_or_404(user, pk):
    doc = get_object_or_404(MedicalDocument.objects.select_related("patient"), pk=pk)
    if not can_view_history(user, doc.patient):
        raise Http404
    return doc


@never_cache
@login_required
def document_detail(request, pk):
    doc = _get_document_or_404(request.user, pk)
    return render(request, "records/document_detail.html", {"doc": doc})


@never_cache
@login_required
def document_file(request, pk):
    doc = _get_document_or_404(request.user, pk)
    return FileResponse(doc.file.open("rb"), filename=doc.original_name)